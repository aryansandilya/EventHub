# Ticket type deletion and issued tickets

The application manages ticket types alongside purchased or issued tickets. Deleting a ticket type changes what can be sold from that definition. The issued tickets attached to it may still be needed at check-in, so the deletion route checks whether the definition is already in use.

The current route also applies a role boundary. Use the tests as the source for the verified cases: an unscoped organizer is denied, an issued ticket is preserved, and an administrator can remove an unused ticket type.

## Source files

- [Flask routes and ticket models](../app.py)
- [Deletion protection tests](../tests/test_ticket_deletion.py)
