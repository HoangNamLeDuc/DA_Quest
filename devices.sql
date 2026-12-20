SELECT TRIM(device) AS device_id,
       COUNT(DISTINCT TRIM(customer)) AS customer_count,
       GROUP_CONCAT(DISTINCT TRIM(customer)) AS names
FROM transactions
WHERE TRIM(device) <> '' AND TRIM(customer) <> ''
GROUP BY TRIM(device)
HAVING COUNT(DISTINCT TRIM(customer)) > 1
ORDER BY device_id;
