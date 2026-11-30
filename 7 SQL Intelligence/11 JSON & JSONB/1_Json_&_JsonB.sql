select * from customers

alter table customers add column prefernces jsonb;

update customers 
set prefernces = '{
	"Languages" : "Hindi",
	"Emil_op" : true,
	"Hobbies" : ["gym" , "coding"]
}'::jsonb
where customer_id = 1; 

select prefernces->'Languages' from customers;

select prefernces? 'city' from customers;


select * 
from customers
where prefernces @> '{"Languages" : "Hindi"}';