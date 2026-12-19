# Ticket type deletion and issued tickets

The application manages ticket types alongside purchased or issued tickets. Deleting a ticket type changes what can be sold from that definition. The issued tickets attached to it may still be needed at check-in, so the deletion route checks whether the definition is already in use.

The current route also applies a role boundary. Use the tests as the source for the verified cases: an unscoped organizer is denied, an issued ticket is preserved, and an administrator can remove an unused ticket type.

## Source files

- [Flask routes and ticket models](../app.py)
- [Deletion protection tests](../tests/test_ticket_deletion.py)

## Find the record involved in a ticket issue

Start with the event and distinguish the ticket type, the order, and the issued ticket. The organizer's ticket type defines what can be offered. An attendee's ticket records an issued item associated with a purchase and is used for their pass. A deletion test about a ticket type exercises a different record from a cancellation or pass download for a specific ticket.

The [Flask models and routes](../app.py) keep those operations together. Search for `TicketType`, `Ticket`, `/my-tickets`, and `/pass/download` to see which records each control reads.
