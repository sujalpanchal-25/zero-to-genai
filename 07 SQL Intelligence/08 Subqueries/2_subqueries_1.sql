select * from customer_profiles;
select * from customers;
select * from products;
select * from sales;
select * from locations;

insert into customer_profiles(customer_id,gender)
select c.customer_id,Null
from customers c
where customer_id not in (
select  customer_id from customer_profiles
);


select * from sales
where product_id in (
select product_id 
from products where category = 'Electronics'
)

update sales
set discount = discount + 5
where location_id in (
select location_id
	from locations
	where state = 'Gujarat');

delete from sales
where product_id in(
 select product_id
 from products
 where unit_price <= 100
);
