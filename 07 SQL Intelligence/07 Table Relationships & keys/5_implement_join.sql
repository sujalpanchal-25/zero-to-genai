select * from customers;
select * from products;
select * from locations;


select * from customers c
inner join products s
	on c.id = s.product_id
	order by c.id , s.product_id;

select * from customers c
left join products s
	on c.id = s.product_id
	order by c.id , s.product_id;