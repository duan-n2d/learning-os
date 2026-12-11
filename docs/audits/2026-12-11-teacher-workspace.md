# Teacher Workspace: personal dashboard first

Learning OS currently has one shared application token and one learner data space. The `Nhìn lại` page is the personal evidence dashboard: graded objective answers, review outcomes, concept gaps and now versioned open practice attempts. It must not be described as a classroom or teacher analytics product.

## Current editorial workflow

1. Run `npm run content:coverage` and review the report for all ten tracks.
2. Open a representative entry, advanced and final lesson in each track. Check learning objective, prerequisite, worked example, open practice, assessment and remediation link manually. A count of linked resources is not proof of quality.
3. Use `Nhìn lại` and the practice history in each step lesson to compare the learner's own work. Open practice has no automated score or teacher review.
4. Review AI Tutor feedback with consented cases and the rubric in `docs/chat-quality-evaluation.md` before calling it reliable.

## Required model before multi learner access

Introduce accounts and stable learner IDs before classes or assignments. Every learner owned row (activity, answers, notes, cards, chats, practice attempts and knowledge imports) needs an owner ID enforced in queries and authorization tests. Courses need an author ID; class membership and assignment submissions need separate permission tables. A teacher may see a learner's work only through an active class membership and a scoped assignment or explicit grant. Aggregate analytics should preserve this boundary. Migration must map current single user rows to one owner without exposing them to newly created accounts.

Do not enable a roster or teacher role on top of the current shared token. Until identity and ownership are in place, `Nhìn lại` remains a personal dashboard.
