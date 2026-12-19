# ADR 0002 Verification and points

**Status** Accepted.

Keep task review, the reward ledger, achievement records, and review notifications in one PostgreSQL transaction. Lock the submission while reviewing. Lock the student row before updating achievements to serialize reward calculations for that student. Add uniqueness constraints for challenge-period submissions, per-submission reward, first passed quiz reward and student badges.

Snapshot the challenge reward in the submission. A later edit to a challenge cannot change the value of a pending submission. Keep imported task completions and scores in the legacy schema, separate from the verified ledger.

Store validated JPEG evidence in an isolated binary table inside PostgreSQL. The upload and pending record commit together and authorization is enforced before reading bytes. Images are limited and re-encoded to remove metadata. This simplifies local development and backup. Private object storage with a transactional outbox is a future option when evidence volume makes database storage costly.

Use session authentication and same-origin React for the versioned API. Use PostgreSQL as the authoritative store for scores and count categories. Defer Redis leaderboard caching and Celery until measured traffic or delivery requirements justify them.
