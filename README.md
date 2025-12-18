# On-Demand EC2 Hosting with Serverless Control Plane

This project demonstrates a **CloudOps-style pattern for running on-demand compute** using AWS, where resources are started only when needed, monitored during use, and shut down automatically to control cost.

While the workload in this case is a Satisfactory dedicated game server, the underlying design applies to **any bursty, user-initiated compute workload**.

---

## Why This Exists

Always-on compute is expensive and often unnecessary. Many workloads:
- Are used intermittently
- Require fast startup
- Do not justify 24/7 runtime costs

This project explores how to:
- Start EC2 instances on demand
- Expose control safely to end users
- Detect real workload activity
- Shut systems down automatically when idle
- Avoid persistent infrastructure for orchestration

---

## Architecture Overview

**Compute**
- AWS EC2 (`t3.xlarge`)
- Ubuntu Server 22.04
- SteamCMD-managed application runtime

**Control Plane**
- AWS Lambda (Python)
- API Gateway (HTTP API)

**User Interface**
- Discord slash commands:
  - Start
  - Stop
  - Status

No always-on orchestration servers are required.

---

## Networking

- Custom VPC
- Public subnets
- Security groups scoped to required traffic only:
  - **UDP:** `7777`
  - **TCP:** `7777`, `8888`

---

## Operational Behavior

- EC2 instance is stopped by default
- User initiates startup via Discord
- Instance boots and reports status
- Activity is monitored at the network level
- Instance shuts down automatically after sustained inactivity

---

## Key Operational Challenges

### 1. Detecting Real Activity on UDP Workloads

**Problem**  
Traditional Linux tools (`ss`, `netstat`) provide poor visibility into UDP session state. This caused false idle detections while users were actively connected.

**Solution**  
Implemented a traffic-based watchdog using `/proc/net/dev` that samples byte deltas over a rolling window to distinguish gameplay traffic from background noise.

**Result**  
Reliable idle detection without prematurely terminating active sessions.

---

### 2. Discord Interaction Timeouts

**Problem**  
Discord requires responses within three seconds. Lambda cold starts and EC2 state checks often exceeded this limit.

**Solution**
- Increased Lambda memory allocation to reduce cold start latency
- Implemented Discord’s deferred response pattern to acknowledge commands immediately and complete operations asynchronously

---

### 3. Linux Process & Permission Management

**Problem**  
Managing SteamCMD and server binaries across user contexts (`root` vs `ubuntu`) caused permission and locking issues.

**Solution**  
Implemented a dedicated `systemd` service to:
- Enforce consistent UID/GID execution
- Handle restarts automatically
- Ensure clean lifecycle management

---

### 4. Undocumented TCP Port Dependencies

**Problem**  
Despite official documentation emphasizing UDP traffic, clients failed to connect reliably with UDP-only security group rules.

**Discovery**  
Through packet inspection and iterative testing, it became clear that initial handshakes require inbound TCP traffic on ports `7777` and `8888`.

**Solution**
Security groups were updated to explicitly allow:
- **UDP:** `7777`
- **TCP:** `7777`, `8888`

**Outcome**  
Connectivity stabilized immediately, highlighting the importance of validating real traffic behavior rather than relying solely on vendor documentation.

---

## Cost Characteristics

By combining on-demand startup, automated shutdown, and dynamic IP discovery:

- **EC2 runtime:** ~$0.17/hour (only while active)
- **EBS storage:** ~$3/month
- **Typical monthly cost:** ~$5–$15 (usage dependent)

This replaces a ~$120/month always-on server with equivalent functionality.

---

## Technologies Used

**AWS**
- EC2
- Lambda
- API Gateway
- CloudWatch
- VPC
- IAM

**Languages**
- Python (boto3)
- Bash

**OS & Tools**
- Ubuntu Server
- systemd
- SteamCMD
- Discord Developer Portal
