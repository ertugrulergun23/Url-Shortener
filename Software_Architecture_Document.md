## Scenario: Linkly for E-commerce Campaigns

A large online retailer runs dozens of simultaneous marketing campaigns across push notifications, SMS, email newsletters, influencer posts, and printed catalogs, and each channel needs short, trackable links that are easy to share and fit within SMS length limits.The marketing team creates links before a campaign, often with custom names like `/bf-sneakers` and different teams must be able to see only the links and reports belonging to their own brand.When a flash sale begins and a push notification reaches millions of devices, hundreds of thousands of customers tap the same link within seconds, and every one of them must reach the right product page almost instantly, because each extra moment of delay costs real sales. Campaign managers should can watch metrics about their campaigns to manage the stocks, future campaigns, discount amounts etc. Sometimes a product sells out or a wrong price is discovered, and the affected link has to be disabled or redirected to a fallback page immediately. The platform team is small, so the system must be simple to operate and recover quickly from failures, and while losing a few click records during an incident is acceptable, a link must never send customers to the wrong page, and the analytics pipeline must never break the redirect itself.
## Use Cases
- UC-1: Creating short links. User gives a long url and the system return a short url for redirecting. By default system creates an link with record id of this long url but users can define aliases.
- UC-2: Redirecting. Visitor click the short link, system redirect the visitor and record clicking event.
- UC-3: Link creators can watch metrics about their links.
- UC-4: Link creators can deactivate their links immediatly for some emergency situations.
## Quality Attributes
1. Performance: System must be generate fast responses to users.
2. Scalability/Elasticity: Especially in campaign seasons, there can will be millions of requests. 
3. Simplicity: Due to the small development team system must be simple to the development process can be handled well.
## Diagrams
### 1. Context

![Context Diagram](./images/linkly_context.drawio.png)
### 2. Container
![Container Diagram](./images/LinklyContainer.jpg)
### 3.Components
- App Persistence
	1. db : Database connection
	2. models: Data structure models
	3. crud: Database functions
- App Bussines
	1. JWT:  Json web token functions
	2. core: Fundamental bussines logic
	3. redis_client: Redis connection and functions
- App Presentation
	1. api: API endpoints and controls
- Analytic Persistence
	1. db: Database connection
	2. models: Data structure models
	3. crud: Database functions
- Analytic Bussines
	1. JWT:  Json web token functions
	2. core: Fundamental bussines logic
	3. redis_client: Redis connection and functions
- Analytic Presentation
	1. api: API endpoints and controls

## Technology Stack
- FastAPI
- Redis
- Postgresql
- Docker
- Kubernetes
## Architecture Decision Records

### ADR-001: Separate the App Service and the Analytics Service

**Status:** Accepted

### Context
Linkly has two very different jobs. The first is managing links and redirecting visitors. The second is collecting and reporting click data. Redirecting must be extremely fast and must never fail. During a flash sale, hundreds of thousands of people can click the same link within seconds. The analytics side has to process all of those clicks, which is heavy and bursty work.

One of our main rules is that **the analytics pipeline must never break the redirect itself**.

### Decision
We split the system into two independent services:

- **App Service:** link creation, link management, authentication and redirecting.
- **Analytics Service:** storing click events and serving metrics to campaign managers.

The two services are deployed separately and scale separately. The App Service never waits for the Analytics Service.

### Alternatives Considered
- **Single monolith:** Simpler to run, but a slow report query or a click spike could slow down redirects. Rejected because it breaks our main reliability rule.
- **Many small microservices (auth, links, redirect, analytics):** Better isolation, but too much operational work for a small team. Rejected.

### Consequences
- (+) An analytics failure or overload cannot take down redirects.
- (+) Each service can scale on its own. Analytics can fall behind without hurting users.
- (-) We have two services to deploy, monitor and secure.
- (-) Some code (JWT checks, Redis client) is needed in both services.

### Related
UC-2, UC-3, Performance, Scalability, Simplicity

---

## ADR-002: Each Service Owns Its Own Database

**Status:** Accepted

### Context
Link data (short code, target URL, status, brand) is small, read-heavy and must be correct. Click data is huge, write-heavy and can tolerate small losses. If both live in the same database, millions of click inserts could slow down the queries that redirects depend on.

### Decision
Each service has its own PostgreSQL database and is the only one allowed to access it:

- **App Service DB:** users, brands, links.
- **Analytics Service DB:** raw click events and aggregated metrics.

The services share data only through APIs or events, never through direct database access. Each service has its own persistence layer (`db`, `models`, `crud`), as shown in the component diagram.

### Alternatives Considered
- **One shared database:** Simpler, but click writes can hurt link reads, and the two services become tightly coupled. Rejected.
- **A different database type for analytics (for example ClickHouse):** Faster for big analytical queries, but adds a new technology to learn and operate. Rejected for now. We may revisit it if click volume outgrows PostgreSQL.

### Consequences
- (+) Heavy click writes cannot slow down link lookups.
- (+) Each database can be tuned, backed up and scaled on its own.
- (-) We cannot join link data and click data in SQL. The Analytics Service stores the `link_id` and `brand_id` it receives with each event.
- (-) More databases to back up and monitor.

### Related
UC-2, UC-3, Performance, Simplicity

---

## ADR-003: Use Redis Streams for Click Events

**Status:** Accepted

### Context
Every redirect creates a click event that the Analytics Service must store. This must happen asynchronously, so a slow or broken analytics pipeline never delays the redirect. We need a queue between the two services. Losing a few click records during an incident is acceptable. Our team is small, and we already run Redis for caching.

### Decision
We use **Redis Streams** as the event queue.

- After sending the redirect, the App Service adds a click event to a stream (`XADD`) with a very short timeout. If this fails, the event is dropped and a counter is increased. The redirect is never affected.
- The Analytics Service reads events with a **consumer group**, saves them in batches and acknowledges them.
- The stream has a **maximum length**, so memory cannot grow without limit if the consumer is down.
- If a stream is not healthy, we accept that some events are lost.

### Alternatives Considered
- **Kafka:** Very durable and scalable, but complex to run and expensive for a small team. Rejected for now. We may move to it if we need stronger delivery guarantees or much higher volume.
- **RabbitMQ or a cloud queue:** Good options, but they add a new system to operate. Rejected because Redis already covers our needs.
- **Direct HTTP call from App Service to Analytics Service:** Simple, but couples the two services and needs extra protection against slowdowns. Rejected.
- **Writing to the analytics database directly:** Puts load on the redirect path. Rejected.

### Consequences
- (+) No new infrastructure. Redis is already part of the stack.
- (+) Redirects stay fast and independent of analytics.
- (+) Consumer groups allow us to add more analytics workers when needed.
- (-) Durability is weaker than Kafka. Events can be lost if Redis fails or the stream hits its size limit. The business accepts this.
- (-) Streams use Redis memory, so we monitor stream length and consumer lag.

### Related
UC-2, UC-3, Performance, Simplicity, ADR-001

---

## ADR-004: Use FastAPI (Python) as the Application Framework

**Status:** Accepted

### Context
We need a web framework that is fast enough for high-traffic redirects, easy for a small team to learn and maintain, and good at building REST APIs. The same framework will be used in both services.

### Decision
We use **FastAPI** with Python for both the App Service and the Analytics Service.

- Async support lets one instance handle many concurrent requests while waiting for Redis or the database.
- Type hints and Pydantic give automatic request validation and generated API documentation.
- It has first-class support for dependency injection, which keeps our layered structure (presentation, business, persistence) clean and testable.

### Alternatives Considered
- **Go:** Faster and lighter, which would be great for redirects. Rejected because the team is more productive in Python and we can scale horizontally to compensate.
- **Node.js (Express/NestJS):** Good async performance, but offers no clear benefit over FastAPI for our team.
- **Django / Flask:** Django is heavier than we need, and Flask lacks built-in async and validation.

### Consequences
- (+) Fast development, readable code, low learning curve.
- (+) Good enough performance, because redirects are mostly served from Redis.
- (-) A single Python instance handles fewer requests than Go or Rust. We need more pods during campaigns.
- (-) If redirect traffic grows far beyond expectations, we may move only the redirect path into a lightweight service written in another language.

### Related
Performance, Scalability, Simplicity

---

## ADR-005: Use PostgreSQL as the Main Database

**Status:** Accepted

### Context
We need a database for links, users, brands and click data. Custom aliases such as `/bf-sneakers` must be unique, even when two people try to create the same one at the same time. Data about links must be correct and consistent. The team needs a technology it already knows and that is simple to run.

### Decision
We use **PostgreSQL** for both the App Service and the Analytics Service (in separate databases, see ADR-002).

- A **unique constraint** on the alias or short code makes sure duplicates are impossible, even under race conditions.
- ACID transactions keep link changes consistent.
- It is mature, well documented and widely supported as a managed service.
- For analytics, we can use table partitioning by date and pre-aggregated tables to keep queries fast.

### Alternatives Considered
- **NoSQL (DynamoDB, MongoDB, Cassandra):** Scale very well for simple key lookups, but make uniqueness rules, joins and reporting harder. Rejected for simplicity. Redis already handles the fast lookup path.
- **MySQL:** Would also work, but the team prefers PostgreSQL features such as partitioning and richer data types.
- **ClickHouse or TimescaleDB for analytics:** Better for very large click volumes. Not needed at the beginning, and it would add a new technology.

### Consequences
- (+) Strong consistency and uniqueness guarantees.
- (+) One database technology to learn, back up and monitor.
- (-) Scaling writes is harder than with some NoSQL systems. The Redis cache and the queue protect the database from peak traffic.
- (-) If click data grows very large, we may need to move analytics to a specialized database.

### Related
UC-1, UC-3, Simplicity, Performance
