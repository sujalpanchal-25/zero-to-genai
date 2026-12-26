select * from customers;

create Table cus_profile(
id int primary key,
city varchar(20),
Fees Real
);

insert into cus_profile (id,city,Fees) values
(19,'Bhopal',7999),
(17,'Mumbai',5999);

select  *  from cus_profile;

alter table cus_profile
add constraint fk_cus_id
foreign key (id)
References customers(id);

select * from 
customers c
Join cus_profile cp
on c.id = cp.id;