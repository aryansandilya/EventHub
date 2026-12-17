# Verify the ticket deletion safeguards

For the code path behind this check, see the [walkthrough](ticket-deletion.md).

1. Use a local or test database containing disposable events and ticket types.
2. Read the setup in `tests/test_ticket_deletion.py` and run `python -m unittest discover -s tests -p test_ticket_deletion.py` according to the project test environment.
3. Compare the issued-ticket path with the unused-ticket path. Confirm that the role and the ticket type usage both affect the outcome.

## Expected result

The test suite shows an unscoped organizer denied, an issued ticket left intact, and an unused ticket type removable by an administrator.

## References

- [Ticket deletion scenarios](../tests/test_ticket_deletion.py)
