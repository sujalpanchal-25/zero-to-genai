select * from sales;
select * from customers;

select * from 
sales s 
where s.unit_price = (
select max(unit_price) from sales 
);

select s.* , p.product_name from 
sales s
join products p
on s.product_id = p.product_id
where s.product_id in (
select product_id from products 
where category = 'Electronics'
)

select * from 
sales
where product_id in(
select product_id from
products
where category = 'Electronics'
)

select * from customers 
where customer_id in (
select customer_id from sales 
group by customer_id
having sum(unit_price) > 5000
)
order by customer_id


select product_id,product_name,        
(
select COALESCE(sum(s.quantity),0)
from sales s
where s.product_id = p.product_id
) as total_quantity_sold
from  products p;

select 
c.customer_id,
c.customer_name,
s.unit_p
from (
	select customer_id,
		sum(unit_price) as unit_p
		from sales 
		group by customer_id
) as s
join customers c 
on c.customer_id = s.customer_id
order by s.unit_p desc
limit 2;

select c.*
from customers c
where exists
(
select 1
from sales s
where c.customer_id = s.customer_id
)

select c.*
from customers c
where not exists
(
select 1
from sales s
where c.customer_id = s.customer_id
)

select s.*
from sales s
where s.sale_date = (
select max(s2.sale_date)
from sales s2
	where s2.customer_id = s.customer_id
)


