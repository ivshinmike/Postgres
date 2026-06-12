-- Агрегирующий запрос: сумма заказов по каждому пользователю
-- Показывает всех пользователей, даже без заказов (LEFT JOIN)
-- Сортировка по сумме заказов по убыванию

SELECT 
    u.id,
    u.name,
    u.age,
    COALESCE(SUM(o.amount), 0) as total_amount,
    COUNT(o.id) as orders_count
FROM users_1 u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name, u.age
ORDER BY total_amount DESC;
