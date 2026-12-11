# LangGraph Learning Project - SQL

1. Create a PostgreSQL database, for example:
   `createdb langgraph_learning`

2. Run:
   `psql -d langgraph_learning -f schema.sql`

3. Then run:
   `psql -d langgraph_learning -f seed.sql`

The application uses the `postgres` database and the `prja` schema by default. If you use those defaults, run:
`psql -U postgres -d postgres -f schema.sql`
and then:
`psql -U postgres -d postgres -f seed.sql`

The schema is intentionally small:
- users
- projects
- research_sessions
- messages
- documents

It is designed to grow later for RAG, tools, LangGraph state, evaluations, authentication, and other learning topics without requiring a new project.

## Amazon-like learning store

Run these after the base scripts:

```text
psql -U postgres -d postgres -f commerce_schema.sql
psql -U postgres -d postgres -f commerce_seed.sql
```

The commerce schema adds addresses, products, orders, order items, and support issues. The seed file creates three demo users, addresses, products, two orders, and one support issue. It is safe to run again.

Useful store endpoints:

- `GET /store/dashboard` — products, recent orders, and support inbox for the UI
- `GET /store/products?category=Books` — database-backed product listing
- `GET /store/orders?user_id=1` — orders for a customer
- `GET /store/issues?status=open` — support queue
- `GET /store/search?q=keyboard` — a first database-search tool for a LangGraph agent
