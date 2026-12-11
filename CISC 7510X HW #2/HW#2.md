CISC 7510 HW# 2 (due by 4th class;): Install PostgreSQL

As a `simple' review of SQL, do `Sample Questions' at the end of: [**sql2.pdf**](https://theparticle.com/cs/bc/dbsys/sql2.pdf); For the same database, also answer the following questions:

1. Find the company with most employees.
2. Find employees who make more than the average salary within their company.
3. Find employees who make more than the median salary within their company.
4. Find employees whose salary is an outlier (above 2 standard deviations) within their comapny.
5. Find employees whose salary is an outlier (above 95th percentile) within their comapny.
6. Find the company with the highest number of outlying salaries (your choice which outlier to use).
7. Find the company with most non-managing employees.
8. Find the company with highest average difference between manager salary and non-manager employee salary.
9. Assume that each non-managing employee genererates around 2x their salary in revenue. Managing employees don't directly contribute to revenue. Estimate revenue and ``profit'' for each company (assume profit = revenue - all_salaries).
10. Calculate salary skew for profitable (profit > 0) companies from question 9.

---

> **Sample Questions from [sql2.pdf](https://theparticle.com/cs/bc/dbsys/sql2.pdf)**

································································

**Question 1. Find 'John Doe's Manager's Name.**

```sql
SELECT manager_name
FROM manages
WHERE employee_name = 'John Doe';
```

**Question 2. Find employees whom 'John Doe' manages.**

```sql
SELECT employee_name
FROM manages
WHERE manager_name = 'John Doe';
```

**Question 3. Find all companies that have exactly 75 employees.**

```sql
SELECT company_name
FROM works
GROUP BY company_name
HAVING COUNT(*) = 75;
```

**Question 4. Find in how many cities 'First Bank Corp.' is located.**

```sql
SELECT COUNT(DISTINCT city) AS number_of_cities
FROM company
WHERE company_name = 'First Bank Corp.';
```

**Question 5. Find how many employees work for 'CitiBank' in New York.**

```sql
SELECT COUNT(*) AS number_of_employees
FROM employee e
```

---

**Homework Questions#2**

**Q1. Find the company with most employees.**

```sql
SELECT company_name,
       COUNT(*) AS employee_count
FROM works
GROUP BY company_name
ORDER BY employee_count DESC
LIMIT 1;
```

**Q2. Find employees who make more than the average salary within their company.**

```sql
SELECT w.employee_name,
       w.company_name,
       w.salary
FROM works w
WHERE w.salary > (
    SELECT AVG(w2.salary)
    FROM works w2
    WHERE w2.company_name = w.company_name
);
```

**Q3. Find employees who make more than the median salary within their company.**

```sql
SELECT w.employee_name,
       w.company_name,
       w.salary
FROM works w
WHERE w.salary > (
    SELECT PERCENTILE_CONT(0.5)
           WITHIN GROUP (ORDER BY w2.salary)
    FROM works w2
    WHERE w2.company_name = w.company_name
);
```

**Q4. Find employees whose salary is an outlier (above 2 standard deviations) within their company.**

```sql
SELECT w.employee_name,
       w.company_name,
       w.salary
FROM works w
WHERE w.salary > (
    SELECT AVG(w2.salary) + 2 * STDDEV_POP(w2.salary)
    FROM works w2
    WHERE w2.company_name = w.company_name
);
```

**Q5. Find employees whose salary is an outlier (above 95th percentile) within their company.**

```sql
SELECT w.employee_name,
       w.company_name,
       w.salary
FROM works w
WHERE w.salary > (
    SELECT PERCENTILE_CONT(0.95)
           WITHIN GROUP (ORDER BY w2.salary)
    FROM works w2
    WHERE w2.company_name = w.company_name
);
```

**Q6. Find the company with the highest number of outlying salaries.**

Outlier definition used: salary above 2 standard deviations within the company.

```sql
WITH salary_outliers AS (
    SELECT w.employee_name,
           w.company_name,
           w.salary
    FROM works w
    WHERE w.salary > (
        SELECT AVG(w2.salary) + 2 * STDDEV_POP(w2.salary)
        FROM works w2
        WHERE w2.company_name = w.company_name
    )
)
SELECT company_name,
       COUNT(*) AS outlier_count
FROM salary_outliers
GROUP BY company_name
ORDER BY outlier_count DESC
LIMIT 1;
```

**Q7. Find the company with most non-managing employees.**

```sql
SELECT w.company_name,
       COUNT(*) AS non_manager_count
FROM works w
WHERE NOT EXISTS (
    SELECT 1
    FROM manages m
    WHERE m.manager_name = w.employee_name
)
GROUP BY w.company_name
ORDER BY non_manager_count DESC
LIMIT 1;
```

**Q8. Find the company with highest average difference between manager salary and non-manager employee salary.**

```sql
WITH classified AS (
    SELECT w.employee_name,
           w.company_name,
           w.salary,
           EXISTS (
               SELECT 1
               FROM manages m
               WHERE m.manager_name = w.employee_name
           ) AS is_manager
    FROM works w
)
SELECT company_name,
       AVG(salary) FILTER (WHERE is_manager)
       - AVG(salary) FILTER (WHERE NOT is_manager)
       AS average_salary_difference
FROM classified
GROUP BY company_name
HAVING COUNT(*) FILTER (WHERE is_manager) > 0
   AND COUNT(*) FILTER (WHERE NOT is_manager) > 0
ORDER BY average_salary_difference DESC
LIMIT 1;
```

**Q9. Estimate revenue and profit for each company.**

Assumption: each non-managing employee generates about 2x their salary in revenue. Managing employees do not directly contribute to revenue. Profit = revenue - all_salaries.

```sql
WITH classified AS (
    SELECT w.employee_name,
           w.company_name,
           w.salary,
           EXISTS (
               SELECT 1
               FROM manages m
               WHERE m.manager_name = w.employee_name
           ) AS is_manager
    FROM works w
)
SELECT company_name,
       SUM(
           CASE
               WHEN NOT is_manager THEN 2 * salary
               ELSE 0
           END
       ) AS estimated_revenue,
       SUM(salary) AS all_salaries,
       SUM(
           CASE
               WHEN NOT is_manager THEN 2 * salary
               ELSE 0
           END
       ) - SUM(salary) AS profit
FROM classified
GROUP BY company_name
ORDER BY company_name;
```

**Q10. Calculate salary skew for profitable companies from Question 9.**

Interpretation used: salary skew = population third standardized moment.

```sql
WITH classified AS (
    SELECT w.employee_name,
           w.company_name,
           w.salary,
           EXISTS (
               SELECT 1
               FROM manages m
               WHERE m.manager_name = w.employee_name
           ) AS is_manager
    FROM works w
),
company_finance AS (
    SELECT company_name,
           SUM(
               CASE
                   WHEN NOT is_manager THEN 2 * salary
                   ELSE 0
               END
           ) - SUM(salary) AS profit
    FROM classified
    GROUP BY company_name
),
company_stats AS (
    SELECT company_name,
           AVG(salary) AS avg_salary,
           STDDEV_POP(salary) AS salary_stddev
    FROM works
    GROUP BY company_name
)
SELECT w.company_name,
       AVG(POWER(w.salary - cs.avg_salary, 3))
       / NULLIF(POWER(cs.salary_stddev, 3), 0) AS salary_skew
FROM works w
JOIN company_finance cf
    ON w.company_name = cf.company_name
JOIN company_stats cs
    ON w.company_name = cs.company_name
WHERE cf.profit > 0
GROUP BY w.company_name,
         cs.avg_salary,
         cs.salary_stddev
ORDER BY w.company_name;
```
