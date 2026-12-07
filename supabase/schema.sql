-- قاعدة بيانات المرحلة الأولى — عدي الهمزاني للتدريب والتطوير
-- (4 جداول حسب القسم 12 من وثيقة التصميم)
-- ملاحظة: هذا الملف لم يُطبَّق على أي مشروع بعد. طبّقه بعد مراجعته.

create extension if not exists pgcrypto;

-- 1) الخدمات والبرامج: يغذي صفحة الخدمات وبطاقات الرئيسية
create table if not exists public.services_courses (
  id          uuid primary key default gen_random_uuid(),
  slug        text unique not null,
  title       text not null,
  category    text not null check (category in ('training', 'kits', 'consulting')),
  hours       text,
  description text,
  syllabus    jsonb not null default '[]'::jsonb,
  is_published boolean not null default true,
  sort_order  int not null default 0,
  created_at  timestamptz not null default now()
);

-- 2) الصور والفيديو والملفات: يغذي صفحتي الوسائط ومكتبة الملفات
create table if not exists public.media_files (
  id         uuid primary key default gen_random_uuid(),
  type       text not null check (type in ('img', 'vid', 'pdf')),
  title      text not null,
  url        text not null,
  meta       text,
  sort_order int not null default 0,
  created_at timestamptz not null default now()
);

-- 3) تقييمات العملاء: تستقبل التقييم ولا تُعرض إلا بعد اعتماد المدرب
create table if not exists public.client_evaluations (
  id                 uuid primary key default gen_random_uuid(),
  client_name        text,
  course             text,
  instructor_rating  smallint check (instructor_rating between 1 and 5),
  content_rating     smallint check (content_rating between 1 and 5),
  rating             numeric(2,1) generated always as ((instructor_rating + content_rating) / 2.0) stored,
  comment            text,
  is_approved        boolean not null default false,
  created_at         timestamptz not null default now()
);

-- 4) رسائل مركز التواصل: تصل فوراً وتُحفظ للمراجعة
create table if not exists public.contact_messages (
  id          uuid primary key default gen_random_uuid(),
  sender_name text not null,
  phone       text not null,
  subject     text,
  message     text not null,
  created_at  timestamptz not null default now()
);

-- ---------- الصلاحيات (Row Level Security) ----------
alter table public.services_courses  enable row level security;
alter table public.media_files       enable row level security;
alter table public.client_evaluations enable row level security;
alter table public.contact_messages  enable row level security;

-- المحتوى العام للقراءة
create policy "public read services" on public.services_courses
  for select using (is_published);
create policy "public read media" on public.media_files
  for select using (true);

-- الزائر يرسل تقييماً أو رسالة فقط، ولا يقرأ الرسائل
create policy "public insert evaluations" on public.client_evaluations
  for insert with check (is_approved = false);
create policy "public read approved evaluations" on public.client_evaluations
  for select using (is_approved);

create policy "public insert contact" on public.contact_messages
  for insert with check (true);
