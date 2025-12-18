# Satisfactory Cloud: Serverless-Orchestrated Dedicated Hosting

A high-performance game server architecture featuring automated lifecycle management, custom Discord integration, and proactive cost optimization.

---

## Architecture Overview

This project leverages a hybrid cloud approach to deliver an **on-demand multiplayer gaming experience** while minimizing operational costs.

**Compute**
- AWS EC2 (`t3.xlarge`)
- Ubuntu Server
- SteamCMD

**Orchestration**
- AWS Lambda (Python)
- Triggered via API Gateway (HTTP API)

**Interface**
- Discord Slash Commands
  - Start
  - Stop
  - Status

## Networking

- Custom VPC
- Isolated public and private subnets
- Security group rules for required ports:
  - **UDP:** `7777`
  - **TCP:** `7777`, `8888`


---

## Key Features

### Dynamic Server Discovery
Automatically fetches the instance’s public IP and posts it to Discord, avoiding the cost of a static Elastic IP.

### Cost Optimization Watchdog
A custom Bash *Watchdog* script monitors real UDP traffic and shuts down the instance when idle, reducing AWS costs by up to **90%**.

### Serverless Control Plane
A zero-infrastructure Discord bot manages the EC2 lifecycle without requiring a persistent server or listener.

---

## Technical Challenges (and Solutions)

### 1. The “UDP Ghost” Problem

**Challenge**  
Standard Linux tools (`ss`, `netstat`) do not track UDP sessions the same way they do TCP connections. This caused traditional auto-shutdown logic to incorrectly assume the server was idle while players were connected.

**Solution**  
Implemented a traffic-based detection script using `/proc/net/dev`. By sampling byte deltas over a two-minute window, the script reliably distinguishes active gameplay traffic from background noise, preventing premature shutdowns.

---

### 2. Discord’s 3-Second Timeout

**Challenge**  
Discord requires an interaction response within three seconds. AWS Lambda cold starts and EC2 metadata queries frequently exceeded this window.

**Solution**  
- Increased Lambda memory allocation to improve CPU performance
- Implemented Discord’s **Deferred Response (Type 5)** pattern  
  - Immediately acknowledges the command
  - Processes AWS operations asynchronously in the background

---

### 3. SteamCMD Permission Hurdles

**Challenge**  
Managing SteamCMD and Satisfactory binaries across multiple user contexts (`root` vs `ubuntu`) caused permission conflicts and execution locks.

**Solution**  
Created a dedicated `systemd` service to manage the server lifecycle, ensuring:
- Correct UID/GID execution
- Automatic restarts on failure
- Clean process management

---

### 4. Unexpected TCP Port Requirements

**Challenge**  
Official Satisfactory documentation primarily emphasizes UDP traffic for multiplayer gameplay. However, during real-world deployment, the server remained unreachable by clients despite correct UDP rules being in place.

**Discovery**  
Through packet inspection, connection attempts, and iterative security group testing, it became clear that the server also requires inbound **TCP traffic on ports 7777 and 8888** for initial handshakes and service communication. This behavior was undocumented and non-obvious based on official guidance.

**Solution**  
Security group rules were updated to explicitly allow:
- **UDP:** `7777`
- **TCP:** `7777`, `8888`

Once these TCP ports were opened, client connectivity stabilized immediately and consistently across restarts.

**Outcome**  
This adjustment resolved intermittent connection failures and reinforced the importance of validating real traffic behavior rather than relying solely on vendor documentation.

---

## Tech Stack

**Cloud**
- AWS EC2
- AWS Lambda
- API Gateway
- CloudWatch
- VPC
- IAM

**Languages**
- Python (Boto3)
- Bash

**Tools**
- SteamCMD
- Discord Developer Portal
- Ubuntu Server 22.04

---

## Project Gallery

### Discord Bot
<img width="636" height="495" alt="discordBot" src="https://github.com/user-attachments/assets/c68de57d-e28a-4ad3-b46a-be16c7c402fa" />

### Resource Map
<img width="1660" height="363" alt="resourceMap" src="https://github.com/user-attachments/assets/861d2c44-759e-42f9-900d-8b512899bd64" />

### Server Status
<img width="1089" height="216" alt="serverStatus" src="https://github.com/user-attachments/assets/57355c39-c210-4e19-a6fa-4cfde6ef26ec" />

---

## Cost Breakdown

By combining automated shutdown logic with dynamic IP discovery, the estimated monthly cost for a high-performance dedicated server (normally ~$120/month) is reduced to:

- **Instance runtime:** ~$0.17/hour (only while playing)
- **EBS storage:** ~$3.00/month
- **Total:** ~$5–$15/month (usage dependent)
