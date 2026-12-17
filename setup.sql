-- Выполнить целиком в SQL Editor отдельного проекта Supabase.
begin;
create schema if not exists nr_private;
revoke all on schema nr_private from public, anon, authenticated;
create table if not exists nr_private.daily (
  player uuid not null references auth.users(id) on delete cascade,
  mode integer not null check(mode between 1 and 3),
  day date not null,
  nick text not null,
  country text not null,
  score integer not null check(score between 1 and 100000),
  achieved timestamptz not null,
  primary key (player,mode,day)
);
alter table nr_private.daily enable row level security;
revoke all on nr_private.daily from public, anon, authenticated;
create index if not exists nr_day on nr_private.daily(mode,day,score desc);

create or replace function public.nr_submit(p_mode integer,p_score integer,p_ms integer,p_nick text,p_country text)
returns boolean language plpgsql security definer set search_path='' as $$
declare
  uid uuid := auth.uid();
  stamp timestamptz := clock_timestamp();
begin
  if uid is null or p_mode is null or p_mode not between 1 and 3
     or p_score is null or p_score not between 1 and 100000
     or p_ms is null or p_ms < greatest(1,(p_score-1)*40)
     or p_nick is null or p_nick !~ '^[A-Za-zА-Яа-яЁё0-9_-]{3,18}$'
     or p_country is null or p_country !~ '^[A-Z]{2}$'
     or not (p_country = any(string_to_array('AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW',' ')))
  then raise exception 'Invalid result'; end if;
  insert into nr_private.daily as d(player,mode,day,nick,country,score,achieved)
  values(uid,p_mode,(stamp at time zone 'UTC')::date,p_nick,p_country,p_score,stamp)
  on conflict (player,mode,day) do update set
    nick=excluded.nick,country=excluded.country,score=excluded.score,achieved=excluded.achieved
  where d.score < excluded.score;
  return true;
end;
$$;

create or replace function public.nr_board(p_mode integer,p_span text)
returns table(nick text,country text,score integer,achieved text)
language sql stable security definer set search_path='' as $$
  with winners as (
    select distinct on (d.player) d.*
      from nr_private.daily d
      where d.mode=p_mode and d.day >=
        case p_span
          when 'all' then date '0001-01-01'
          when 'year' then date_trunc('year',now() at time zone 'UTC')::date
          when 'month' then date_trunc('month',now() at time zone 'UTC')::date
          when 'week' then date_trunc('week',now() at time zone 'UTC')::date
          else date 'infinity'
        end
      order by d.player,d.score desc,d.achieved
  )
  select w.nick,w.country,w.score,to_char(w.achieved at time zone 'UTC','YYYY-MM-DD')
  from winners w order by w.score desc,w.achieved,w.player limit 100;
$$;
revoke all on function public.nr_submit(integer,integer,integer,text,text) from public,anon,authenticated;
grant execute on function public.nr_submit(integer,integer,integer,text,text) to authenticated;
revoke all on function public.nr_board(integer,text) from public,anon,authenticated;
grant execute on function public.nr_board(integer,text) to anon,authenticated;
notify pgrst,'reload schema';
commit;
