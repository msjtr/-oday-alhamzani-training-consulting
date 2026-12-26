-- قاعدة بيانات موقع عدي الهمزاني (مشروع adi-training). آمن لإعادة التشغيل.
-- لا يُكتب هنا بريد ولا كلمة مرور ولا مفتاح سري، لأن المستودع عام.

create schema if not exists private;
revoke all on schema private from public, anon;
grant usage on schema private to authenticated;

-- ===== المشرفون: بمعرّف الحساب نفسه لا بالبريد =====
create table if not exists private.admins (user_id uuid primary key references auth.users(id) on delete cascade, created_at timestamptz not null default now());
do $$ begin
  -- ينقل المشرفين المؤكدين من القائمة القديمة ثم يحذفها
  if to_regclass('private.admin_emails') is not null then
    execute 'insert into private.admins (user_id) select u.id from auth.users u join private.admin_emails a on a.email = lower(u.email) where u.email_confirmed_at is not null on conflict do nothing';
    if exists (select 1 from private.admins) then execute 'drop table private.admin_emails'; end if;
  end if;
end $$;

create or replace function private.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$ select exists (select 1 from private.admins where user_id = (select auth.uid())); $$;
revoke all on function private.is_admin() from public, anon;
grant execute on function private.is_admin() to authenticated;

create or replace function public.am_i_admin() returns boolean
language sql stable security invoker set search_path = '' as $$ select private.is_admin(); $$;
revoke all on function public.am_i_admin() from public, anon;
grant execute on function public.am_i_admin() to authenticated;

-- ===== الحسابات =====
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  name text not null default '' check (char_length(name) <= 120),
  phone text not null default '' check (char_length(phone) <= 20),
  active boolean not null default true,
  created_at timestamptz not null default now()
);
create or replace function private.new_profile() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id, name, phone)
  values (new.id, left(coalesce(new.raw_user_meta_data->>'name', ''), 120), left(coalesce(new.raw_user_meta_data->>'phone', ''), 20))
  on conflict (id) do nothing;
  return new;
end $$;
revoke all on function private.new_profile() from public, anon, authenticated;
drop trigger if exists new_profile on auth.users;
create trigger new_profile after insert on auth.users for each row execute function private.new_profile();
insert into public.profiles (id) select id from auth.users on conflict do nothing;

create or replace function private.is_active() returns boolean
language sql stable security definer set search_path = '' as $$ select coalesce((select active from public.profiles where id = (select auth.uid())), false); $$;
revoke all on function private.is_active() from public, anon;
grant execute on function private.is_active() to authenticated;

-- ===== المحتوى: أقسام وعناصر يديرها المشرف =====
create table if not exists public.sections (
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('photos','videos','posts','files','courses','kits')),
  name text not null check (char_length(name) between 2 and 60),
  sort int not null default 100,
  unique (kind, name)
);
create table if not exists public.items (
  id bigint generated always as identity primary key,
  kind text not null,
  section text not null,
  title text not null check (char_length(title) between 1 and 1200),
  data jsonb not null default '{}' check (jsonb_typeof(data) = 'object' and pg_column_size(data) <= 8000),
  sort bigint not null default 0,
  visible boolean not null default true,
  created_at timestamptz not null default now(),
  foreign key (kind, section) references public.sections (kind, name) on update cascade
);
create index if not exists items_kind_sort on public.items (kind, sort);
create table if not exists public.settings (key text primary key check (char_length(key) <= 40), value jsonb not null check (pg_column_size(value) <= 4000));
insert into public.settings values ('visitors', '{"on":1,"tot":1,"every":2,"win":5,"min":1}') on conflict do nothing;

-- ===== التسجيل في الدورات =====
create table if not exists public.registrations (
  id bigint generated always as identity primary key,
  user_id uuid default auth.uid() references auth.users(id) on delete set null,
  name text not null check (char_length(name) between 2 and 120),
  phone text not null check (phone ~ '^05[0-9]{8}$'),
  course text not null check (char_length(course) between 2 and 200),
  status text not null default 'new' check (status in ('new','ok','no')),
  cert_path text check (char_length(cert_path) <= 200),
  created_at timestamptz not null default now()
);
create index if not exists registrations_user on public.registrations (user_id);

-- ===== الرسائل والاستبانتان =====
create table if not exists public.contact_messages (
  id uuid primary key default gen_random_uuid(),
  sender_name text not null check (char_length(sender_name) between 1 and 120),
  phone text not null check (char_length(phone) between 3 and 120),
  subject text check (char_length(subject) <= 200),
  message text not null check (char_length(message) between 1 and 2000),
  is_handled boolean not null default false,
  created_at timestamptz not null default now()
);
create table if not exists public.course_surveys (
  id uuid primary key default gen_random_uuid(),
  client_name text check (char_length(client_name) <= 120),
  course text not null check (char_length(course) <= 200),
  goals text not null check (char_length(goals) <= 60),
  benefit text not null check (char_length(benefit) <= 60),
  content_quality text not null check (char_length(content_quality) <= 60),
  hall text check (char_length(hall) <= 60),
  hall_notes text check (char_length(hall_notes) <= 500),
  coverage text not null check (char_length(coverage) <= 60),
  delivery text not null check (char_length(delivery) <= 60),
  responsiveness text not null check (char_length(responsiveness) <= 60),
  tools text not null check (char_length(tools) <= 60),
  punctuality text not null check (char_length(punctuality) <= 60),
  recommend text not null check (char_length(recommend) <= 60),
  repeat text not null check (char_length(repeat) <= 60),
  opinion text check (char_length(opinion) <= 500),
  recommendations text check (char_length(recommendations) <= 500),
  future_courses text check (char_length(future_courses) <= 500),
  created_at timestamptz not null default now()
);
create table if not exists public.site_surveys (
  id uuid primary key default gen_random_uuid(),
  visitor_name text check (char_length(visitor_name) <= 120),
  role text not null check (char_length(role) <= 60),
  heard_from text check (char_length(heard_from) <= 60),
  site_ease text not null check (char_length(site_ease) <= 60),
  found text not null check (char_length(found) <= 60),
  course_info text not null check (char_length(course_info) <= 60),
  reply_speed text not null check (char_length(reply_speed) <= 60),
  format text check (char_length(format) <= 60),
  overall smallint not null check (overall between 1 and 5),
  improve text check (char_length(improve) <= 500),
  testimony text check (char_length(testimony) <= 500),
  consent text check (consent in ('نعم، باسمي', 'نعم، بدون اسمي', 'لا')),
  is_approved boolean not null default false,
  created_at timestamptz not null default now(),
  constraint approve_needs_consent check (not is_approved or (consent is not null and consent <> 'لا' and testimony is not null))
);

-- حد ضد الإغراق: 30 إرسالا في الدقيقة لكل جدول
create or replace function private.limit_inserts() returns trigger
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  execute format('select count(*) from %I.%I where created_at > now() - interval ''1 minute''', tg_table_schema, tg_table_name) into n;
  if n >= 30 then raise exception 'too many submissions, try again later'; end if;
  return new;
end $$;
revoke all on function private.limit_inserts() from public, anon, authenticated;

-- ===== الصلاحيات =====
do $$
declare t text;
begin
  foreach t in array array['profiles','sections','items','settings','registrations','contact_messages','course_surveys','site_surveys'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated', t);
    execute format('drop policy if exists "admin all" on public.%I', t);
    execute format('create policy "admin all" on public.%I for all to authenticated using ((select private.is_admin())) with check ((select private.is_admin()))', t);
  end loop;
  foreach t in array array['sections','items','settings'] loop
    execute format('grant select on public.%I to anon', t);
    execute format('grant select, insert, update, delete on public.%I to authenticated', t);
    execute format('drop policy if exists "public read" on public.%I', t);
  end loop;
  foreach t in array array['registrations','contact_messages','course_surveys','site_surveys'] loop
    execute format('grant select, update, delete on public.%I to authenticated', t);
    execute format('drop trigger if exists limit_inserts on public.%I', t);
    execute format('create trigger limit_inserts before insert on public.%I for each row execute function private.limit_inserts()', t);
    execute format('drop policy if exists "visitor insert" on public.%I', t);
    execute format('create policy "visitor insert" on public.%I for insert to anon, authenticated with check (true)', t);
  end loop;
end $$;
create policy "public read" on public.sections for select to anon, authenticated using (true);
create policy "public read" on public.items for select to anon, authenticated using (visible);
create policy "public read" on public.settings for select to anon, authenticated using (true);

-- الزائر والمتدرب يكتبان هذه الخانات فقط، والحالة والاعتماد للمشرف وحده
grant insert (name, phone, course) on public.registrations to anon, authenticated;
grant insert (sender_name, phone, subject, message) on public.contact_messages to anon, authenticated;
grant insert (client_name, course, goals, benefit, content_quality, hall, hall_notes, coverage, delivery, responsiveness, tools, punctuality, recommend, repeat, opinion, recommendations, future_courses) on public.course_surveys to anon, authenticated;
grant insert (visitor_name, role, heard_from, site_ease, found, course_info, reply_speed, format, overall, improve, testimony, consent) on public.site_surveys to anon, authenticated;

drop policy if exists "visitor insert" on public.registrations;
create policy "visitor insert" on public.registrations for insert to anon with check (user_id is null);
drop policy if exists "trainee insert" on public.registrations;
create policy "trainee insert" on public.registrations for insert to authenticated with check (user_id = (select auth.uid()) and (select private.is_active()));
drop policy if exists "own read" on public.registrations;
create policy "own read" on public.registrations for select to authenticated using (user_id = (select auth.uid()));

grant select on public.profiles to authenticated;
grant update (name, phone) on public.profiles to authenticated;
drop policy if exists "own read" on public.profiles;
create policy "own read" on public.profiles for select to authenticated using (id = (select auth.uid()));
drop policy if exists "own update" on public.profiles;
create policy "own update" on public.profiles for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));

-- ===== إدارة الحسابات للمشرف =====
create or replace function public.admin_users() returns table (id uuid, name text, phone text, email text, admin boolean, active boolean, created_at timestamptz)
language plpgsql stable security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'not allowed' using errcode = '42501'; end if;
  return query select p.id, p.name, p.phone, u.email::text, exists (select 1 from private.admins a where a.user_id = p.id), p.active, p.created_at
    from public.profiles p join auth.users u on u.id = p.id order by p.created_at desc limit 500;
end $$;
create or replace function public.admin_set_active(p_user uuid, p_active boolean) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not private.is_admin() or exists (select 1 from private.admins where user_id = p_user) then raise exception 'not allowed' using errcode = '42501'; end if;
  update public.profiles set active = p_active where id = p_user;
end $$;
revoke all on function public.admin_users(), public.admin_set_active(uuid, boolean) from public, anon;
grant execute on function public.admin_users(), public.admin_set_active(uuid, boolean) to authenticated;

-- ===== آراء معتمدة للنشر =====
create or replace function public.approved_testimonials()
returns table (author text, testimony text, rating smallint, created_at timestamptz)
language sql stable security definer set search_path = '' as $$
  select case when s.consent = 'نعم، باسمي' then s.visitor_name end, s.testimony, s.overall, s.created_at
  from public.site_surveys s
  where s.is_approved and s.consent in ('نعم، باسمي', 'نعم، بدون اسمي') and s.testimony is not null
  order by s.created_at desc limit 30;
$$;
revoke all on function public.approved_testimonials() from public;
grant execute on function public.approved_testimonials() to anon, authenticated;

-- ===== الزوار: أعداد فعلية بلا اسم ولا عنوان شبكة =====
create table if not exists private.visitors (sid uuid primary key, first_seen timestamptz not null default now(), last_seen timestamptz not null default now());
create index if not exists visitors_last on private.visitors (last_seen);
create index if not exists visitors_first on private.visitors (first_seen);
create table if not exists private.visit_hours (h timestamptz primary key, n int not null default 0);
create or replace function public.visit(p_sid uuid) returns json
language plpgsql security definer set search_path = '' as $$
declare w int; prev timestamptz; hr timestamptz := date_trunc('hour', now());
begin
  select last_seen into prev from private.visitors where sid = p_sid;
  if prev is null then
    if (select count(*) from private.visitors where first_seen > now() - interval '1 minute') < 120 then
      insert into private.visitors (sid) values (p_sid) on conflict do nothing;
      insert into private.visit_hours values (hr, 1) on conflict (h) do update set n = private.visit_hours.n + 1;
    end if;
  elsif prev < now() - interval '20 seconds' then
    update private.visitors set last_seen = now() where sid = p_sid;
    if prev < hr then insert into private.visit_hours values (hr, 1) on conflict (h) do update set n = private.visit_hours.n + 1; end if;
  end if;
  select least(greatest(coalesce((value->>'win')::int, 5), 1), 1440) into w from public.settings where key = 'visitors';
  return json_build_object('now', (select count(*) from private.visitors where last_seen > now() - make_interval(mins => coalesce(w, 5))), 'total', (select count(*) from private.visitors));
end $$;
create or replace function public.admin_visit_hours() returns int[]
language plpgsql stable security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'not allowed' using errcode = '42501'; end if;
  return (select array_agg(coalesce(x.n, 0) order by g.i) from generate_series(0, 23) g(i)
    left join (select extract(hour from h at time zone 'Asia/Riyadh')::int i, sum(n)::int n from private.visit_hours where h > now() - interval '30 days' group by 1) x on x.i = g.i);
end $$;
revoke all on function public.visit(uuid), public.admin_visit_hours() from public;
grant execute on function public.visit(uuid) to anon, authenticated;
grant execute on function public.admin_visit_hours() to authenticated;

-- ===== التخزين: media عام للقراءة، certs خاص بصاحب الشهادة =====
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values
  ('media', 'media', true, 52428800, array['image/jpeg','image/png','image/webp','image/gif','video/mp4','video/webm','video/quicktime','application/pdf','application/zip','application/x-zip-compressed','application/msword','application/vnd.openxmlformats-officedocument.wordprocessingml.document','application/vnd.ms-powerpoint','application/vnd.openxmlformats-officedocument.presentationml.presentation','application/vnd.ms-excel','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet']),
  ('certs', 'certs', false, 10485760, array['application/pdf','image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = excluded.public, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;
drop policy if exists "adi admin files" on storage.objects;
create policy "adi admin files" on storage.objects for all to authenticated
  using (bucket_id in ('media','certs') and (select private.is_admin())) with check (bucket_id in ('media','certs') and (select private.is_admin()));
drop policy if exists "adi own cert" on storage.objects;
create policy "adi own cert" on storage.objects for select to authenticated
  using (bucket_id = 'certs' and exists (select 1 from public.registrations r where r.cert_path = storage.objects.name and r.user_id = (select auth.uid())));

-- ===== حذف جداول التصميم القديم =====
drop table if exists public.services_courses;
drop table if exists public.media_files;

-- المحتوى الابتدائي: يُضاف مرة واحدة إذا كانت الجداول فارغة
insert into public.sections (kind, name, sort)
select * from (values
  ('photos', 'التكريم', 1),
  ('photos', 'الورش والدورات', 2),
  ('photos', 'المبادرات البيئية', 3),
  ('photos', 'جامعة حائل', 4),
  ('photos', 'الشراكات', 5),
  ('photos', 'الشهادات', 6),
  ('videos', 'لقاءات تدريبية', 1),
  ('videos', 'لقاءات تلفزيونية', 2),
  ('videos', 'مبادرات', 3),
  ('posts', 'التدريب', 1),
  ('posts', 'التكريم', 2),
  ('posts', 'التطوع', 3),
  ('courses', 'الإدارة والقيادة', 1),
  ('courses', 'التطوع والمجتمع', 2),
  ('courses', 'السلامة والأمن', 3),
  ('courses', 'المال والأعمال', 4),
  ('courses', 'التقنية والتسويق', 5),
  ('courses', 'القانون والحوكمة', 6),
  ('courses', 'تطوير الذات', 7),
  ('kits', 'جاهزة', 1),
  ('kits', 'حسب الطلب', 2),
  ('files', 'أدلة المتدربين', 1),
  ('files', 'نماذج وتمارين', 2),
  ('files', 'عروض الدورات', 3)
) v(kind, name, sort) where not exists (select 1 from public.sections);
insert into public.items (kind, section, title, data, sort)
select v.kind, v.section, v.title, v.data::jsonb, v.sort from (values
  ('photos', 'التكريم', 'تسلّم جائزة التميز البيئي من أمير منطقة حائل', '{"img":"img/e/award.webp"}', 10),
  ('photos', 'التكريم', 'التخرج من الزمالة السعودية للاستثمار الاجتماعي', '{"img":"img/e/zamala-2.webp"}', 20),
  ('photos', 'التكريم', 'تكريم مؤسسة الديوانية', '{"img":"img/e/diwaniya.webp"}', 30),
  ('photos', 'التكريم', 'شهادة مقيّم برامج التنمية من مركز الأثر', '{"img":"img/e/enap-1.webp"}', 40),
  ('photos', 'التكريم', 'تكريم مجلس شباب حائل', '{"img":"img/e/youth-2.webp"}', 50),
  ('photos', 'التكريم', 'تكريم بعد دورة الاستثمار الاجتماعي', '{"img":"img/e/social-2.webp"}', 60),
  ('photos', 'التكريم', 'شهادة شكر من جمعية نشاط', '{"img":"img/e/nashat-3.webp"}', 70),
  ('photos', 'الورش والدورات', 'تقديم دورة الاستثمار الاجتماعي', '{"img":"img/e/social-1.webp"}', 80),
  ('photos', 'الورش والدورات', 'ورشة تفعيل الفرق التطوعية', '{"img":"img/e/ncnp-1.webp"}', 90),
  ('photos', 'الورش والدورات', 'ورشة المركز الوطني للقطاع غير الربحي', '{"img":"img/e/ncnp-3.webp"}', 100),
  ('photos', 'الورش والدورات', 'أثناء العرض', '{"img":"img/e/ncnp-4.webp"}', 110),
  ('photos', 'الورش والدورات', 'مع المشاركين', '{"img":"img/e/ncnp-2.webp"}', 120),
  ('photos', 'الورش والدورات', 'معسكر تحدي الاستثمار الاجتماعي', '{"img":"img/e/impact-1.webp"}', 130),
  ('photos', 'الورش والدورات', 'لقاء «ما لا تقوله الكتب»', '{"img":"img/e/etbar.webp"}', 140),
  ('photos', 'الورش والدورات', 'ورشة السلامة والصحة المهنية', '{"img":"img/e/nashat-2.webp"}', 150),
  ('photos', 'الورش والدورات', 'متدربو ورشة السلامة', '{"img":"img/e/nashat-1.webp"}', 160),
  ('photos', 'الورش والدورات', 'تكريم متدربي TOT', '{"img":"img/e/tot-1.webp"}', 170),
  ('photos', 'المبادرات البيئية', 'مبادرة «بيئتنا مستقبلنا» الثالثة', '{"img":"img/e/env-1.webp"}', 180),
  ('photos', 'المبادرات البيئية', 'جولة أمير المنطقة في المبادرة', '{"img":"img/e/env-3.webp"}', 190),
  ('photos', 'المبادرات البيئية', 'جدارية المبادرة', '{"img":"img/e/env-4.webp"}', 200),
  ('photos', 'المبادرات البيئية', 'حضور المبادرة', '{"img":"img/e/env-2.webp"}', 210),
  ('photos', 'جامعة حائل', 'تكريم البرامج المعتمدة', '{"img":"img/e/accred-2.webp"}', 220),
  ('photos', 'جامعة حائل', 'حفل التكريم', '{"img":"img/e/accred-3.webp"}', 230),
  ('photos', 'جامعة حائل', 'تخرج ماجستير القانون', '{"img":"img/e/master.webp"}', 240),
  ('photos', 'جامعة حائل', 'شراكة جمعية جود مع جامعة حائل', '{"img":"img/e/jood-uoh-1.webp"}', 250),
  ('photos', 'جامعة حائل', 'توقيع عقد الشراكة', '{"img":"img/e/jood-uoh-2.webp"}', 260),
  ('photos', 'الشراكات', 'فعالية «خذ الشور» بجادة 30', '{"img":"img/e/khudh.webp"}', 270),
  ('photos', 'الشراكات', 'حفل تخرج الزمالة', '{"img":"img/e/zamala-1.webp"}', 280),
  ('photos', 'الشراكات', 'تكريم الداعمين بمجلس شباب حائل', '{"img":"img/e/youth-1.webp"}', 290),
  ('photos', 'الشهادات', 'شهادة ENAP لتقييم التنمية', '{"img":"img/e/enap-2.webp"}', 300),
  ('photos', 'الشهادات', 'شهادة عمادة شؤون الطلاب', '{"img":"img/e/uoh-thanks.webp"}', 310),
  ('photos', 'الشهادات', 'شكر جمعية حائل للتنمية البشرية', '{"img":"img/e/interview-thanks.webp"}', 320),
  ('photos', 'الشهادات', 'شكر مؤسسة الديوانية', '{"img":"img/e/wish-thanks.webp"}', 330),
  ('photos', 'الشهادات', 'شكر مبادرة تلاق', '{"img":"img/e/talaq.webp"}', 340),
  ('photos', 'الشهادات', 'درع المجلس البلدي', '{"img":"img/e/council.webp"}', 350),
  ('videos', 'لقاءات تدريبية', 'لقاء «ما لا تقوله الكتب» ضمن برنامج كنز الحكمة', '{"img":"img/e/v-lesson.webp","d":"نوفمبر 2026","l":"1:09","u":"https://x.com/adyhmzany/status/2121186065109135727"}', 10),
  ('videos', 'لقاءات تدريبية', 'دورة الاستثمار الاجتماعي في غرفة حائل', '{"img":"img/e/v-social.webp","d":"ديسمبر 2025","l":"0:54","u":"https://x.com/adyhmzany/status/1999235622817427553"}', 20),
  ('videos', 'لقاءات تدريبية', 'مستشارًا في فعالية «خذ الشور» بجادة 30', '{"img":"img/e/v-khudh.webp","d":"يوليو 2024","l":"1:59","u":"https://x.com/adyhmzany/status/1813639938321301996"}', 30),
  ('videos', 'لقاءات تدريبية', 'ورشة تطوير مدراء التطوع مع المركز الوطني', '{"img":"img/e/v-ncnp.webp","d":"مايو 2024","l":"0:58","u":"https://x.com/adyhmzany/status/1786745720604594674"}', 40),
  ('videos', 'لقاءات تلفزيونية', 'لقاء قناة الإخبارية عن جهود المتطوعين بحائل', '{"img":"img/e/v-ekh.webp","d":"مارس 2023","l":"2:23","u":"https://x.com/adyhmzany/status/1635761445630623745"}', 50),
  ('videos', 'لقاءات تلفزيونية', 'مداخلة عن جهود المتطوعين بمنطقة حائل', '{"img":"img/e/yt1.webp","d":"","l":"14:14","u":"https://www.youtube.com/watch?v=EGMaTxNJb2Q"}', 60),
  ('videos', 'لقاءات تلفزيونية', 'إنجاح الحملة الوطنية للحرب على المخدرات', '{"img":"img/e/yt2.webp","d":"","l":"3:09","u":"https://www.youtube.com/watch?v=A-2FyJjQt3Y"}', 70),
  ('videos', 'مبادرات', 'مبادرة تحقيق أمنية مع مؤسسة الديوانية', '{"img":"img/e/v-wish.webp","d":"سبتمبر 2023","l":"2:04","u":"https://x.com/adyhmzany/status/1700572034223247723"}', 80),
  ('videos', 'مبادرات', 'مداخلة في مبادرة تلاق', '{"img":"img/e/yt3.webp","d":"","l":"2:01","u":"https://www.youtube.com/watch?v=_fJ4Kri_Edg"}', 90),
  ('videos', 'مبادرات', 'إتمام برنامج تقييم التنمية مع مركز الأثر', '{"img":"img/e/v-enap.webp","d":"فبراير 2023","l":"2:09","u":"https://x.com/adyhmzany/status/1628739192917225475"}', 100),
  ('posts', 'التدريب', 'شكرًا لفريق العمل في جمعية اعتبار على الدعوة الكريمة وحسن التنظيم، وسعدت بتقديم اللقاء التدريبي «ما لا تقوله الكتب» ضمن برنامج #كنز_الحكمة، وبالحضور المميز من الطموحين وتفاعلهم الثري.', '{"d":"13 نوفمبر 2026","v":1,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/etbar.webp"],"u":"https://x.com/adyhmzany/status/2121186065109135727"}', 10),
  ('posts', 'التدريب', 'تكريم 60 من المدربين الحاصلين على شهادة تدريب المدربين TOT بقيادة المستشار عدي.', '{"d":"2 أكتوبر 2026","v":0,"by":"جمعية حائل للتنمية البشرية","h":"humanhail1","im":["img/e/tot-1.webp"],"u":"https://x.com/humanhail1/status/2105939030609166756"}', 20),
  ('posts', 'التدريب', 'ورشة عمل بمناسبة اليوم العالمي للصحة والسلامة المهنية، قدمها الأستاذ عدي الهمزاني.', '{"d":"28 أبريل 2026","v":0,"by":"جمعية نشاط","h":"nashatt23","im":["img/e/nashat-1.webp","img/e/nashat-2.webp","img/e/nashat-3.webp"],"u":"https://x.com/nashatt23/status/2049068578511405215"}', 30),
  ('posts', 'التدريب', 'سعدت بتقديم دورة "الاستثمار الاجتماعي". بالتعاون مع فرع وزارة الموارد البشرية والتنمية الاجتماعية وغرفة حائل والتي استهدفت القطاع الحكومي ورجال الأعمال والقطاع الخاص والقطاع الغير ربحي.', '{"d":"12 ديسمبر 2025","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/social-1.webp","img/e/social-2.webp"],"u":"https://x.com/adyhmzany/status/1999235317304283319"}', 40),
  ('posts', 'التكريم', 'بفضل الله وتوفيقه، أتممت رحلتي بالتخرج ضمن الدفعة الأولى من #الزمالة_السعودية_للاستثمار_الاجتماعي بجامعة الملك سعود.', '{"d":"1 ديسمبر 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/zamala-1.webp","img/e/zamala-2.webp"],"u":"https://x.com/adyhmzany/status/1863327884040954097"}', 50),
  ('posts', 'التدريب', 'تشرفت بخدمة وطني ضمن المستشارين في فعالية #خذ_الشور في مقر #جادة30_حائل', '{"d":"17 يوليو 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/khudh.webp"],"u":"https://x.com/adyhmzany/status/1813626082756563432"}', 60),
  ('posts', 'التكريم', 'أتقدم بالشكر الجزيل لعمادة شؤون الطلاب بجامعة حائل على حرصهم ومتابعتهم لنجاح الأنشطة الطلابية للعام الجامعي 1445هـ ..', '{"d":"11 يونيو 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/uoh-thanks.webp"],"u":"https://x.com/adyhmzany/status/1800627656070984043"}', 70),
  ('posts', 'التكريم', 'أبارك للجميع وللزملاء والزميلات في فرق لجنة الجودة بكلية الشريعة والقانون بجامعة حائل على هذا الإنجاز المتمثل في إعتماد برنامج البكالوريوس في تخصص الشريعة والقانون.', '{"d":"9 يونيو 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/accred-2.webp","img/e/accred-3.webp"],"u":"https://x.com/adyhmzany/status/1799841157125644319"}', 80),
  ('posts', 'التكريم', 'تم بحمدلله حصولي على درجة الماجستير في تخصص القانون بامتياز مع مرتبة الشرف الاولى من جامعة حائل..', '{"d":"23 مايو 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/master.webp"],"u":"https://x.com/adyhmzany/status/1793571120987459786"}', 90),
  ('posts', 'التدريب', 'سعدت بتقديم ورشة عمل عن تفعيل الفرق التطوعية في المنظمات غير الربحية بإشراف المركز الوطني للقطاع غير الربحي.. @ncnp_sa', '{"d":"21 مايو 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/ncnp-1.webp","img/e/ncnp-2.webp","img/e/ncnp-3.webp","img/e/ncnp-4.webp"],"u":"https://x.com/adyhmzany/status/1792921995593625819"}', 100),
  ('posts', 'التدريب', 'تقديم ورشة عمل : "تطوير مدراء التطوع في المنظمات غير الربحية" ، التي شارك فيها عدد كبير من مدراء التطوع على مستوى وطننا الغالي ..', '{"d":"4 مايو 2024","v":1,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/ncnp-poster.webp"],"u":"https://x.com/adyhmzany/status/1786745720604594674"}', 110),
  ('posts', 'التطوع', 'تم بحمدلله نجاح مبادرة #بيئتنا_مستقبلنا التطوعية في نسختها الثالثة والتي تنظمها جمعية العمل التطوعي وخدمة المجتمع بحائل (جود). شكراً لجميع المشاركين والمتطوعين لخدمة هذا الوطن المعطاء..', '{"d":"8 مارس 2024","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/env-1.webp","img/e/env-2.webp","img/e/env-3.webp","img/e/env-4.webp"],"u":"https://x.com/adyhmzany/status/1766059676947333270"}', 120),
  ('posts', 'التدريب', 'تشرفت بتدريب رواد الأعمال الإجتماعيين بمعسكر تحدي الاستثمار الاجتماعي #Impacthon الذي يهدف الى دعم الابتكار والريادة وتطوير مهارات المشاركين.', '{"d":"14 سبتمبر 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/impact-1.webp"],"u":"https://x.com/adyhmzany/status/1702206915802014069"}', 130),
  ('posts', 'التطوع', 'تم بحمدلله نجاح مبادرة تحقيق أمنية التي أطلقتها مؤسسة الديوانية وبالشراكة المجتمعية مع #جمعية_بسمة وبمشاركة جمعية جود التطوعية.', '{"d":"9 سبتمبر 2023","v":1,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/wish-thanks.webp"],"u":"https://x.com/adyhmzany/status/1700571829776044232"}', 140),
  ('posts', 'التدريب', 'أشكر جمعية حائل للتنمية البشرية على إتاحة هذه الفرصة لي لتقديم ورشة عمل عن اجتياز المقابلات الشخصية بتميز والمقدمة مجانا لدعم أبناء الأسر الضمانية.', '{"d":"28 يوليو 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/interview-thanks.webp"],"u":"https://x.com/adyhmzany/status/1684888389206552576"}', 150),
  ('posts', 'التدريب', 'سعدت بتقديم دورة الاستثمار الاجتماعي "أصحاب المصلحة" في نسختها الأولى والثانية، التي ستساهم في إثراء رواد الأعمال الاجتماعيين.', '{"d":"19 يونيو 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/stake-poster.webp"],"u":"https://x.com/adyhmzany/status/1670680442079531009"}', 160),
  ('posts', 'التكريم', 'تسلمت بيد الشكر من سموه الكريم جائزة التميز البيئي الاولى على مستوى المملكة عن مشاركاتي لخدمة وطني في المجال البيئي، أسأل الله أن يكون عملنا خالصا لوجهه الكريم.', '{"d":"8 يونيو 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/award.webp"],"u":"https://x.com/adyhmzany/status/1666772414192136199"}', 170),
  ('posts', 'التطوع', 'بحائل انطلقت مبادرة #تلاق لتعزيز علاقة المسنين وذوي الاعاقة، وقد تشرفت بإنجاح وادارة المبادرة في #حائل', '{"d":"11 أبريل 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/talaq.webp"],"u":"https://x.com/adyhmzany/status/1645868371655950337"}', 180),
  ('posts', 'التطوع', 'جانب من مداخلتي في قناة الاخبارية للحديث عن جهود المتطوعين بمنطقة حائل.', '{"d":"14 مارس 2023","v":1,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/v-ekh.webp"],"u":"https://x.com/adyhmzany/status/1635761445630623745"}', 190),
  ('posts', 'التكريم', 'بفضل الله، أتممت البرنامج الدولي لتقييم التنمية مع #مركز_الأثر بالشراكة مع الجامعة الكندية #ENAP وحصلت على مقيّم معتمد للبرامج التنموية.', '{"d":"23 فبراير 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/enap-1.webp","img/e/enap-2.webp"],"u":"https://x.com/adyhmzany/status/1628727356289417217"}', 200),
  ('posts', 'التكريم', 'سعدت بتكريمي من صاحب السمو الملكي الامير فيصل بن سلطان ال سعود الرئيس الفخري لهذا الكيان العظيم @aldewanih1', '{"d":"7 فبراير 2023","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/diwaniya.webp"],"u":"https://x.com/adyhmzany/status/1622878584669888514"}', 210),
  ('posts', 'التطوع', 'تشرفت اليوم بالانابة عن رئيس وأعضاء مجلس جمعية جود بتوقيع الشراكه المجتمعية مع جامعة حائل.', '{"d":"22 يونيو 2022","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/jood-uoh-1.webp","img/e/jood-uoh-2.webp"],"u":"https://x.com/adyhmzany/status/1539543816910290946"}', 220),
  ('posts', 'التكريم', 'شكراً سمو الأمير فيصل بن فهد لهذا التكريم الحافل لأبناء المنطقة', '{"d":"5 أغسطس 2021","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/youth-2.webp","img/e/youth-1.webp"],"u":"https://x.com/adyhmzany/status/1423352070208372739"}', 230),
  ('posts', 'التطوع', 'الف مبروك لجمعية سفانة الصحية بحائل فقد تم بحمد الله تأسيس وحدة التطوع بالجمعية وفق المعيار الوطني لوحدات إدارة التطوع في المملكة (إدامة).', '{"d":"4 يونيو 2020","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/safana.webp"],"u":"https://x.com/adyhmzany/status/1268406475476676615"}', 240),
  ('posts', 'التكريم', 'شكرا مجلس بلدي حائل للتكريم وفرصة خدمة الدين والوطن بجهودكم ودعمكم شكرا لجميع فريق العمل البيئي والتطوعي', '{"d":"2 يناير 2020","v":0,"by":"عدي بن سعيد الهمزاني","h":"adyhmzany","im":["img/e/council.webp"],"u":"https://x.com/adyhmzany/status/1212654943775207424"}', 250),
  ('courses', 'التطوع والمجتمع', 'تنمية الغطاء النباتي والاستدامة', '{"g":"plant","c":"teal"}', 1),
  ('courses', 'الإدارة والقيادة', 'القيادة التنفيذية وبناء الفرق', '{"g":"compass","c":"navy"}', 2),
  ('courses', 'السلامة والأمن', 'أخصائي صحة وسلامة مهنية', '{"g":"first-aid-kit","c":"saffron"}', 10),
  ('courses', 'الإدارة والقيادة', 'إدارة الفعاليات', '{"g":"calendar-star","c":"navy"}', 20),
  ('courses', 'الإدارة والقيادة', 'إدارة المشاريع الاحترافية PMP', '{"g":"kanban","c":"navy"}', 30),
  ('courses', 'التطوع والمجتمع', 'بناء الشراكات والتحالفات الاستراتيجية', '{"g":"handshake","c":"teal"}', 40),
  ('courses', 'التطوع والمجتمع', 'استراتيجية طلب التبرعات وفق الإجراءات النظامية', '{"g":"hand-coins","c":"teal"}', 50),
  ('courses', 'الإدارة والقيادة', 'كتابة المراسلات الإدارية', '{"g":"envelope-open","c":"navy"}', 60),
  ('courses', 'التطوع والمجتمع', 'الاستثمار الاجتماعي', '{"g":"piggy-bank","c":"teal"}', 70),
  ('courses', 'تطوير الذات', 'كيف تجتاز المقابلات الشخصية بتميز', '{"g":"identification-badge","c":"sky"}', 80),
  ('courses', 'التطوع والمجتمع', 'التطوع الوطني وصناعة المبادرات', '{"g":"flag","c":"teal"}', 90),
  ('courses', 'المال والأعمال', 'فن التعامل مع السائح', '{"g":"airplane-tilt","c":"gold"}', 100),
  ('courses', 'التطوع والمجتمع', 'قيادة الفرق التطوعية', '{"g":"users-four","c":"teal"}', 110),
  ('courses', 'الإدارة والقيادة', 'القائد المبادر', '{"g":"rocket-launch","c":"navy"}', 120),
  ('courses', 'المال والأعمال', 'أساسيات الوعي المالي', '{"g":"wallet","c":"gold"}', 130),
  ('courses', 'السلامة والأمن', 'إدارة الأزمات والمخاطر', '{"g":"warning-octagon","c":"saffron"}', 140),
  ('courses', 'السلامة والأمن', 'مهارات وقائية للوطن', '{"g":"shield-check","c":"saffron"}', 150),
  ('courses', 'تطوير الذات', 'مهارات التعامل مع الضغوطات', '{"g":"brain","c":"sky"}', 160),
  ('courses', 'تطوير الذات', 'فن التأثير والإقناع', '{"g":"magnet","c":"sky"}', 170),
  ('courses', 'المال والأعمال', 'كيف تبدأ مشروعك', '{"g":"storefront","c":"gold"}', 180),
  ('courses', 'القانون والحوكمة', 'مهارات الترافع في المحاكم', '{"g":"gavel","c":"navy"}', 190),
  ('courses', 'تطوير الذات', 'الإبداع في حل المشكلات', '{"g":"puzzle-piece","c":"sky"}', 200),
  ('courses', 'الإدارة والقيادة', 'إدارة الجودة الشاملة TQM', '{"g":"seal-check","c":"navy"}', 210),
  ('courses', 'التقنية والتسويق', 'مسرعات الأعمال والذكاء الاصطناعي', '{"g":"robot","c":"sky"}', 220),
  ('courses', 'القانون والحوكمة', 'حوكمة القطاع غير الربحي', '{"g":"bank","c":"navy"}', 230),
  ('courses', 'السلامة والأمن', 'المهارات الأمنية لرجال الأمن', '{"g":"police-car","c":"saffron"}', 240),
  ('courses', 'المال والأعمال', 'التحليل المالي واتخاذ القرار', '{"g":"chart-line-up","c":"gold"}', 250),
  ('courses', 'الإدارة والقيادة', 'إدارة سلاسل الإمداد والتوريد', '{"g":"truck","c":"navy"}', 260),
  ('courses', 'تطوير الذات', 'مهارات التواصل الفعال', '{"g":"chats-circle","c":"sky"}', 270),
  ('courses', 'التقنية والتسويق', 'التسويق الرقمي', '{"g":"megaphone","c":"sky"}', 280),
  ('courses', 'الإدارة والقيادة', 'المساعد الإداري المحترف', '{"g":"headset","c":"navy"}', 290),
  ('courses', 'المال والأعمال', 'خدمة العملاء الاحترافية', '{"g":"headphones","c":"gold"}', 300),
  ('courses', 'الإدارة والقيادة', 'إدارة الموارد البشرية', '{"g":"user-circle-gear","c":"navy"}', 310),
  ('courses', 'التقنية والتسويق', 'الأمن السيبراني', '{"g":"fingerprint","c":"sky"}', 320),
  ('courses', 'السلامة والأمن', 'إدارة الأزمات والكوارث', '{"g":"fire-extinguisher","c":"saffron"}', 330),
  ('courses', 'المال والأعمال', 'إدارة المخاطر في المشاريع الناشئة', '{"g":"warning-diamond","c":"gold"}', 340),
  ('courses', 'التقنية والتسويق', 'إتقان التسوق الإلكتروني', '{"g":"shopping-cart","c":"sky"}', 350),
  ('courses', 'المال والأعمال', 'دراسة الجدوى للمشاريع الناشئة', '{"g":"magnifying-glass","c":"gold"}', 360),
  ('courses', 'التطوع والمجتمع', 'تصميم المبادرات والمشاريع', '{"g":"pencil-ruler","c":"teal"}', 370),
  ('courses', 'الإدارة والقيادة', 'صناعة القائد الملهم', '{"g":"crown","c":"navy"}', 380),
  ('courses', 'تطوير الذات', 'الإلقاء البارع وفن التأثير', '{"g":"microphone-stage","c":"sky"}', 390),
  ('courses', 'الإدارة والقيادة', 'الاحترافية في إدارة الأعمال', '{"g":"briefcase","c":"navy"}', 400),
  ('courses', 'الإدارة والقيادة', 'قياس الأثر المهني', '{"g":"gauge","c":"navy"}', 410),
  ('courses', 'المال والأعمال', 'الوعي المالي والاستثمار ومكافحة الاحتيال المالي', '{"g":"shield-warning","c":"gold"}', 420),
  ('courses', 'تطوير الذات', 'كيف تختار تخصصك الجامعي', '{"g":"signpost","c":"sky"}', 430),
  ('courses', 'السلامة والأمن', 'الأمن الفكري', '{"g":"lock-key","c":"saffron"}', 440),
  ('courses', 'القانون والحوكمة', 'الجوانب القانونية لرائد الأعمال', '{"g":"scales","c":"navy"}', 450),
  ('courses', 'القانون والحوكمة', 'الملكية الفكرية', '{"g":"copyright","c":"navy"}', 460),
  ('courses', 'التقنية والتسويق', 'أساسيات الحماية والأمن السيبراني', '{"g":"password","c":"sky"}', 470),
  ('courses', 'تطوير الذات', 'هندسة الكلام', '{"g":"quotes","c":"sky"}', 480),
  ('courses', 'تطوير الذات', 'الذكاء الاجتماعي', '{"g":"smiley","c":"sky"}', 490),
  ('courses', 'التطوع والمجتمع', 'مهارات أخصائي الحماية الاجتماعية', '{"g":"umbrella","c":"teal"}', 500),
  ('courses', 'تطوير الذات', 'أسس الابتكار', '{"g":"lightbulb-filament","c":"sky"}', 510),
  ('courses', 'الإدارة والقيادة', 'تطبيق معايير الجودة', '{"g":"list-checks","c":"navy"}', 520),
  ('courses', 'المال والأعمال', 'المبيعات والتسويق وخدمة العملاء', '{"g":"shopping-bag","c":"gold"}', 530),
  ('courses', 'المال والأعمال', 'بناء رحلة العميل', '{"g":"map-trifold","c":"gold"}', 540),
  ('courses', 'تطوير الذات', 'كن خبيرًا', '{"g":"star","c":"sky"}', 550),
  ('courses', 'المال والأعمال', 'بناء الولاء', '{"g":"medal-military","c":"gold"}', 560),
  ('courses', 'السلامة والأمن', 'السلامة والصحة المهنية', '{"g":"hard-hat","c":"saffron"}', 570),
  ('courses', 'تطوير الذات', 'تدريب المدربين', '{"g":"chalkboard-teacher","c":"sky"}', 580),
  ('kits', 'جاهزة', 'حقيبة تنمية الغطاء النباتي', '{"i":"plant","d":"للجهات البيئية والفرق التطوعية: أساسيات الغطاء النباتي والري والتربة مع تطبيق ميداني."}', 10),
  ('kits', 'جاهزة', 'حقيبة القيادة وبناء الفرق', '{"i":"leadership","d":"للقيادات والإدارات: إدارة الفرق واتخاذ القرار وتحويل الأهداف إلى نتائج تُقاس."}', 20),
  ('kits', 'حسب الطلب', 'حقيبة تُصمم لجهتك', '{"i":"gear","d":"نبدأ باحتياج جهتك، ثم نصمم المحتوى والتمارين وأداة القياس المناسبة لها."}', 30)
) v(kind, section, title, data, sort) where not exists (select 1 from public.items);
