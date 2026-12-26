-- قاعدة بيانات موقع عدي الهمزاني (مشروع adi-training)
-- خمسة جداول للموقع + قائمة بريد المشرفين. آمن لإعادة التشغيل.

create schema if not exists private;
revoke all on schema private from public, anon;
grant usage on schema private to authenticated;

-- المشرفون: من بريده هنا وبريده مؤكَّد يدخل لوحة الردود
create table if not exists private.admin_emails (email text primary key check (email = lower(email)));
-- أضف بريد كل مشرف من محرر SQL ولا تكتبه في هذا الملف لأن المستودع عام:
-- insert into private.admin_emails (email) values ('name@example.com');

create or replace function private.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (
    select 1 from auth.users u join private.admin_emails a on a.email = lower(u.email)
    where u.id = (select auth.uid()) and u.email_confirmed_at is not null
  );
$$;
revoke all on function private.is_admin() from public, anon;
grant execute on function private.is_admin() to authenticated;

-- 1) الخدمات والدورات
create table if not exists public.services_courses (
  id uuid primary key default gen_random_uuid(),
  slug text unique not null default ('c-' || substr(gen_random_uuid()::text, 1, 8)),
  title text not null check (char_length(title) between 2 and 200),
  category text not null default 'training' check (category in ('training', 'kits', 'consulting')),
  is_published boolean not null default true,
  sort_order int not null default 500,
  created_at timestamptz not null default now()
);

-- 2) الوسائط والملفات التي يضيفها المشرف
create table if not exists public.media_files (
  id uuid primary key default gen_random_uuid(),
  type text not null check (type in ('img', 'vid', 'pdf')),
  title text not null check (char_length(title) between 2 and 200),
  url text not null check (url ~ '^https://' and char_length(url) <= 1000),
  is_published boolean not null default true,
  sort_order int not null default 0,
  created_at timestamptz not null default now()
);

-- 3) رسائل التواصل
create table if not exists public.contact_messages (
  id uuid primary key default gen_random_uuid(),
  sender_name text not null check (char_length(sender_name) between 1 and 120),
  phone text not null check (char_length(phone) between 3 and 120),
  subject text check (char_length(subject) <= 200),
  message text not null check (char_length(message) between 1 and 2000),
  is_handled boolean not null default false,
  created_at timestamptz not null default now()
);

-- 4) استبانة الدورة والمدرب (17 سؤالا)
create table if not exists public.course_surveys (
  id uuid primary key default gen_random_uuid(),
  client_name text check (char_length(client_name) <= 120),
  course text not null check (char_length(course) <= 200),
  goals text not null check (char_length(goals) <= 60),
  benefit text not null check (char_length(benefit) <= 60),
  content_quality text not null check (char_length(content_quality) <= 60),
  hall text not null check (char_length(hall) <= 60),
  hall_notes text not null check (char_length(hall_notes) <= 500),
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

-- 5) استبانة الموقع العامة (12 سؤالا)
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

-- حد بسيط ضد الإغراق: 30 إرسالا في الدقيقة لكل جدول
create or replace function private.limit_inserts() returns trigger
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  execute format('select count(*) from %I.%I where created_at > now() - interval ''1 minute''', tg_table_schema, tg_table_name) into n;
  if n >= 30 then raise exception 'too many submissions, try again later'; end if;
  return new;
end $$;
revoke all on function private.limit_inserts() from public, anon, authenticated;

-- الصلاحيات
do $$
declare t text;
begin
  foreach t in array array['services_courses','media_files','contact_messages','course_surveys','site_surveys'] loop
    execute format('alter table public.%I enable row level security', t);
    execute format('revoke all on public.%I from anon, authenticated', t);
    execute format('grant select, insert, update, delete on public.%I to authenticated', t);
    execute format('drop policy if exists "admin all" on public.%I', t);
    execute format('create policy "admin all" on public.%I for all to authenticated using ((select private.is_admin())) with check ((select private.is_admin()))', t);
  end loop;
  foreach t in array array['contact_messages','course_surveys','site_surveys'] loop
    execute format('drop trigger if exists limit_inserts on public.%I', t);
    execute format('create trigger limit_inserts before insert on public.%I for each row execute function private.limit_inserts()', t);
    execute format('drop policy if exists "visitor insert" on public.%I', t);
    execute format('create policy "visitor insert" on public.%I for insert to anon with check (true)', t);
  end loop;
  foreach t in array array['services_courses','media_files'] loop
    execute format('grant select on public.%I to anon', t);
    execute format('drop policy if exists "public read" on public.%I', t);
    execute format('create policy "public read" on public.%I for select to anon using (is_published)', t);
  end loop;
end $$;

-- الزائر يكتب الخانات التالية فقط، ولا يقرأ أي رد ولا يعتمد نفسه
grant insert (sender_name, phone, subject, message) on public.contact_messages to anon;
grant insert (client_name, course, goals, benefit, content_quality, hall, hall_notes, coverage, delivery, responsiveness, tools, punctuality, recommend, repeat, opinion, recommendations, future_courses) on public.course_surveys to anon;
grant insert (visitor_name, role, heard_from, site_ease, found, course_info, reply_speed, format, overall, improve, testimony, consent) on public.site_surveys to anon;

-- آراء العملاء المعتمدة: الاسم لا يظهر إلا لمن وافق على نشره باسمه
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

create or replace function public.am_i_admin() returns boolean
language sql stable security invoker set search_path = '' as $$ select private.is_admin(); $$;
revoke all on function public.am_i_admin() from public, anon;
grant execute on function public.am_i_admin() to authenticated;

insert into public.services_courses (slug, title, category, sort_order) values
  ('plant', 'تنمية الغطاء النباتي والاستدامة', 'training', 1),
  ('leadership', 'القيادة التنفيذية وبناء الفرق', 'training', 2),
  ('kits', 'إعداد وتصميم الحقائب التدريبية', 'kits', 3),
  ('course-01', 'أخصائي صحة وسلامة مهنية', 'training', 10),
  ('course-02', 'إدارة الفعاليات', 'training', 11),
  ('course-03', 'إدارة المشاريع الاحترافية PMP', 'training', 12),
  ('course-04', 'بناء الشراكات والتحالفات الاستراتيجية', 'training', 13),
  ('course-05', 'استراتيجية طلب التبرعات وفق الإجراءات النظامية', 'training', 14),
  ('course-06', 'كتابة المراسلات الإدارية', 'training', 15),
  ('course-07', 'الاستثمار الاجتماعي', 'training', 16),
  ('course-08', 'كيف تجتاز المقابلات الشخصية بتميز', 'training', 17),
  ('course-09', 'التطوع الوطني وصناعة المبادرات', 'training', 18),
  ('course-10', 'فن التعامل مع السائح', 'training', 19),
  ('course-11', 'قيادة الفرق التطوعية', 'training', 20),
  ('course-12', 'القائد المبادر', 'training', 21),
  ('course-13', 'أساسيات الوعي المالي', 'training', 22),
  ('course-14', 'إدارة الأزمات والمخاطر', 'training', 23),
  ('course-15', 'مهارات وقائية للوطن', 'training', 24),
  ('course-16', 'مهارات التعامل مع الضغوطات', 'training', 25),
  ('course-17', 'فن التأثير والإقناع', 'training', 26),
  ('course-18', 'كيف تبدأ مشروعك', 'training', 27),
  ('course-19', 'مهارات الترافع في المحاكم', 'training', 28),
  ('course-20', 'الإبداع في حل المشكلات', 'training', 29),
  ('course-21', 'إدارة الجودة الشاملة TQM', 'training', 30),
  ('course-22', 'مسرعات الأعمال والذكاء الاصطناعي', 'training', 31),
  ('course-23', 'حوكمة القطاع غير الربحي', 'training', 32),
  ('course-24', 'المهارات الأمنية لرجال الأمن', 'training', 33),
  ('course-25', 'التحليل المالي واتخاذ القرار', 'training', 34),
  ('course-26', 'إدارة سلاسل الإمداد والتوريد', 'training', 35),
  ('course-27', 'مهارات التواصل الفعال', 'training', 36),
  ('course-28', 'التسويق الرقمي', 'training', 37),
  ('course-29', 'المساعد الإداري المحترف', 'training', 38),
  ('course-30', 'خدمة العملاء الاحترافية', 'training', 39),
  ('course-31', 'إدارة الموارد البشرية', 'training', 40),
  ('course-32', 'الأمن السيبراني', 'training', 41),
  ('course-33', 'إدارة الأزمات والكوارث', 'training', 42),
  ('course-34', 'إدارة المخاطر في المشاريع الناشئة', 'training', 43),
  ('course-35', 'إتقان التسوق الإلكتروني', 'training', 44),
  ('course-36', 'دراسة الجدوى للمشاريع الناشئة', 'training', 45),
  ('course-37', 'تصميم المبادرات والمشاريع', 'training', 46),
  ('course-38', 'صناعة القائد الملهم', 'training', 47),
  ('course-39', 'الإلقاء البارع وفن التأثير', 'training', 48),
  ('course-40', 'الاحترافية في إدارة الأعمال', 'training', 49),
  ('course-41', 'قياس الأثر المهني', 'training', 50),
  ('course-42', 'الوعي المالي والاستثمار ومكافحة الاحتيال المالي', 'training', 51),
  ('course-43', 'كيف تختار تخصصك الجامعي', 'training', 52),
  ('course-44', 'الأمن الفكري', 'training', 53),
  ('course-45', 'الجوانب القانونية لرائد الأعمال', 'training', 54),
  ('course-46', 'الملكية الفكرية', 'training', 55),
  ('course-47', 'أساسيات الحماية والأمن السيبراني', 'training', 56),
  ('course-48', 'هندسة الكلام', 'training', 57),
  ('course-49', 'الذكاء الاجتماعي', 'training', 58),
  ('course-50', 'مهارات أخصائي الحماية الاجتماعية', 'training', 59),
  ('course-51', 'أسس الابتكار', 'training', 60),
  ('course-52', 'تطبيق معايير الجودة', 'training', 61),
  ('course-53', 'المبيعات والتسويق وخدمة العملاء', 'training', 62),
  ('course-54', 'بناء رحلة العميل', 'training', 63),
  ('course-55', 'كن خبيرًا', 'training', 64),
  ('course-56', 'بناء الولاء', 'training', 65),
  ('course-57', 'السلامة والصحة المهنية', 'training', 66),
  ('course-58', 'تدريب المدربين', 'training', 67)
on conflict (slug) do nothing;
