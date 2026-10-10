select * from sales;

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

