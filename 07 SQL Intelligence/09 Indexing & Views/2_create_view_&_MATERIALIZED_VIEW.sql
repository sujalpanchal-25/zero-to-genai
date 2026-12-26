create table viewusers
AS select 
generate_series(1,2000000) id,
md5(random()::text) email;

alter table viewusers
add column status int;

update viewusers
set status = 1
where id between 1 and 50000;

update viewusers
set status = 2
where id between 50001 and 100000;


update viewusers
set status = 3
where id between 100001 and 500000;

update viewusers
set status = 4
where id between 500000 and 2000000;


select count(email) as STA from viewusers
group by status;


select * from viewusers where status = 1;

--query of create view
create view status1 as
select id,email from viewusers where status = 1;


select * from status1;


--create materialized view

create MATERIALIZED VIEW mstatus1 as
select id,email from viewusers where status = 1;


select * from mstatus1;

--refresh MATERIALIZED VIEW
Refresh MATERIALIZED VIEW mstatus1; 