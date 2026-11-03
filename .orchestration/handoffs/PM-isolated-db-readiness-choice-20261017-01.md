# Next scope choice: bounded isolated DB readiness reads

Prepared 2026-10-17 Asia/Seoul, NOT_RUN, not an execution grant. Config-source, ignore, pure adapter tests and actual config --quiet parsing are complete. Next useful prerequisite before isolated DB creation is to establish daemon reachability and conflicts for only the selected resources, rather than repeat config parsing or start a database blindly.

Recommended single user decision: allow existing03, after exact command/process/output independent review and PM activation, one bounded read-only readiness cycle with these five fixed requests, each maximum once:

1. Existing pinned docker.exe info --format '{{.ServerVersion}}|{{.OSType}}' (only daemon version/type; no full info dump).
2. Same CLI image inspect postgres:17-alpine --format '{{.Id}}' (local image only; never pull).
3. Same CLI volume inspect qa-visual-proto-isolated-20261014_isolated_pgdata --format '{{.Name}}'.
4. Same CLI network inspect qa-visual-proto-isolated-20261014_isolated_db --format '{{.Name}}'.
5. Get-NetTCPConnection -LocalPort 5434 -State Listen, project only LocalAddress/LocalPort/State, no process-owner inventory.

Use exact existing CLI path C:/Program Files/Docker/Docker/resources/bin/docker.exe and revalidate recorded executable pin before execution; changed pin stops for review, no fallback/install. No full resource listings, .env/credentials, application/DB connection, filesystem data scan, host-wide inventory or other ports. Stop cycle on permission, timeout or transport uncertainty. Inspect-not-found is not automatically absence: distinguish daemon/request error and exact resource-not-found in final reviewed parser; unknown stays unknown. Existing resource => no reuse/delete/start authorized. Image absent => no download/install. Listener present => no process termination or port reassignment. No queries to existing5433 server or any DB. The actual wrapper/parser/output/cancellation handling must be prepared and independently reviewed before activation; this is a concrete scope proposal, not a claim that future command review already passed.

Purpose: produce an actionable safe target decision for separate development DB without touching existing data. Risk: read-only local Docker daemon and TCP listener metadata access, limited process/runtime use; does not prove resource ownership, full isolation or credentials. No container/volume/network creation/start, image pull/build, migration, native OCR, ACL/security/account change, deletion or push. Old config max1 remains consumed; this is a distinct necessary readiness purpose, not renaming a retry.

Recommend this grouped read-only scope; do not bundle DB creation or secret collection. Suggested concise question for coordinator: 격리 DB를 시작하기 전에 Docker daemon·지정 이미지/볼륨/네트워크·5434 포트만 읽기 전용으로 한 번 확인해도 될까요? 독립 검토 뒤 실행하며 설치·다운로드·DB 시작·데이터 변경은 하지 않습니다.

No current user action has been requested from this PM chat; coordinator should present once and await reply. Requested03/08 solmedium unless review reveals higher complexity, actual unverified. PM Astra/medium. Current execution permission remains false until explicit new approval and review/activation.
