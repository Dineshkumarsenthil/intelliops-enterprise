# Architecture

Client -> Nginx -> services -> PostgreSQL / Redis

Order -> Catalog (price) -> Inventory (reserve) -> Payment (simulated); stock is released if payment fails.
