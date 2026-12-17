-- CI only. Empty disposable PostgreSQL instance, never production!
create role anon;
create role authenticated;
create schema auth;
create table auth.users (id uuid primary key);
insert into auth.users values ('12345678-0000-0000-0000-000000000001');
create function auth.uid() returns uuid language sql as $$
 select '12345678-0000-0000-0000-000000000001'::uuid
$$;
\i setup.sql
set role authenticated;
select public.nr_submit(1,10,5000,'Игрок','RU');
select public.nr_submit(1,2,1000,'Игрок','RU');
select public.nr_submit(2,7,3000,'Player','US');
set role anon;
do $$
declare span text;
begin
  if has_function_privilege('anon','public.nr_submit(integer,integer,integer,text,text)','execute')
    then raise exception 'anon write'; end if;
  foreach span in array array['all','year','month','week'] loop
    if (select score from public.nr_board(1,span)) is distinct from 10
      or (select score from public.nr_board(2,span)) is distinct from 7
      or exists(select from public.nr_board(3,span))
    then raise exception 'bad result'; end if;
  end loop;
end;
$$;
