# Database Performance Analysis

## 1. Benchmark environment

- Database: MySQL 8.0.46
- Table: `products_product`
- Total products: 50,000
- Active products: 50,000
- Distinct SKUs: 50,000

## 2. EXPLAIN results

| Query | type | key | rows | Analysis |
|---|---|---|---:|---|
| `category_id = 3 AND is_active = 1` | ref | `products_pr_categor_50f5f1_idx` | 14402 | Uses composite index on category and active status |
| `is_active = 1` | ALL | NULL | 47235 | Full table scan because the leading column of the composite index is missing |
| `name LIKE '%mu 99%'` | ALL | NULL | 47235 | Leading wildcard prevents efficient B-tree range lookup |
| `sku LIKE 'SKU0099%'` | range | `sku` | 10 | Uses SKU index for prefix matching |
| `stock_qty < 10` | ALL | NULL | 47235 | Full table scan; no suitable stock quantity index |

> Note: The `rows` column represents the optimizer's estimated
> number of rows to examine, not the actual number of rows read.
> These estimates may differ from actual execution statistics.

## 3. Analysis

### 3.1 Composite index and leftmost-prefix rule

The composite index `(category_id, is_active)` supports queries filtering by `category_id` alone or by both `category_id` and `is_active`.

It does not efficiently support queries filtering only by `is_active`, because `category_id` is the leading column.

### 3.2 LIKE and B-tree indexes

`LIKE '%keyword%'` generally cannot use a B-tree index for an efficient range scan because the pattern does not have a fixed prefix.

`LIKE 'prefix%'` can use a B-tree index because MySQL can identify a range of values starting with that prefix.

### 3.3 Stock quantity index

The query `stock_qty < 10` currently performs a full table scan.

An index on `stock_qty` may help if low-stock queries are frequent and selective. However, the actual benefit must be measured against index storage and write overhead.

An index should not be added solely because EXPLAIN reports `type = ALL`.

Adding an index improves some read queries but introduces
additional storage requirements and write overhead because
MySQL must maintain the index during INSERT, UPDATE, and DELETE.

## 4. Conclusion

The benchmark confirms that index design should follow actual query patterns.

- Composite indexes are useful when their leading columns match query conditions.
- Prefix searches can benefit from B-tree indexes.
- Contains searches may require full-text search or a dedicated search engine at larger scale.
- Indexes should be added based on measured workload, selectivity, and write overhead.
