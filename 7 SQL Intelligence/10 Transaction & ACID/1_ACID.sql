Begin;

insert into customers
(first_name,last_name,email,phone)
values
('test','user','test12@example.com','7418529630');

select * from customers;

commit;

Rollback;


--Part 2 for learn Save point

delete from customers where email = 'test12@example.com';

Begin;

insert into customers
(first_name,last_name,email,phone)
values
('test','user','test12@example.com','7418529630');

savepoint insert_value1;

select * from customers;

insert into customers
(first_name,last_name,email,phone)
values
('wrong','user','wrong12@example.com','5510029630');

select * from customers;

rollback to savepoint insert_value1;
release savepoint insert_value1;

select * from customers;

commit;