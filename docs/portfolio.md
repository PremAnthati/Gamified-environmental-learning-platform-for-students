# Resume and interview preparation

## Resume entry

**Prakruthi | Full-stack environmental learning platform**

Python, Django, Django REST Framework, PostgreSQL, React, TypeScript, Docker

- Built a modular Django REST API and React/TypeScript client for classroom assignments, quizzes, evidence submissions, and role-specific dashboards.
- Designed PostgreSQL models and constraints for gated classroom membership, quiz attempts, private evidence and an auditable points ledger. Rehearsed a read-only SQLite transfer and verified imported records field-for-field.
- Implemented authorized task review with Django transactions, row locks, and unique reward constraints. Verified concurrent approvals produce a single ledger entry and student notification.
- Tested backend permissions and data integrity with pytest and PostgreSQL, and exercised student, teacher and administrator workflows in Playwright.

## Interview questions

**How do you prevent duplicate rewards during concurrent approval?**

The review service locks the submission inside `transaction.atomic()`. A second reviewer waits and sees the terminal decision after the first transaction commits. A one-to-one ledger reference and the review constraint enforce uniqueness in the database. Review, points, badge and notification writes roll back together if any write fails.

**Why use session authentication for React?**

React and Django share one origin. Django manages session expiration and sends the session ID in an HttpOnly cookie. The client attaches the CSRF token on state-changing requests. Server-side query scopes still control access to each classroom, submission and evidence file.

**How is learning progress calculated?**

The server divides completed reading records plus distinct passed quizzes by the number of lessons and published quizzes in a module. Replayed lesson completion requests are idempotent. The server evaluates choices and never accepts a browser-calculated score or completion percentage.

**How did you move data from SQLite to PostgreSQL?**

I took a private SQLite snapshot, checked schema and foreign keys, exported data via the Django ORM, applied migrations on PostgreSQL, then loaded the fixture with stable entity IDs. I compared the round trip field-for-field and excluded old sessions and API tokens.

**Why keep evidence in a separate PostgreSQL table?**

This gives the app one atomic write for the submission and its image, while list queries avoid transferring image bytes. The download route authorizes the owner or reviewer. The trade-off is database and backup growth, which could justify private object storage and an outbox as volume increases.

**How do you avoid overstating environmental impact?**

The dashboard counts recorded lessons, quiz attempts, legacy reports and approved challenges. It can report observed participation and evidence review. It does not convert those records to emissions avoided or other impact estimates.
