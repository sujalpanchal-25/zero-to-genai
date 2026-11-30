create  table users 
as select generate_series(1,100000) id,
md5(random()::text) email;

explain (analyze , Buffers)
select * from users where email = 'acb1243';

create index idx_users 
on users(email);

create index idx_users_hash
on users using HASH (email);

create index idx_users_metadata_Gin
on users using gin (email);

