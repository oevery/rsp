# Reserved seating

This is a new service at the concept stage. There is no implementation or integration yet. A seat belongs to one performance. A customer may hold an available seat until a deadline, exclusive. At most one hold can be active on that seat at a time.

Cancellation messages may arrive late. A cancellation applies only to the hold that requested it, even if the same customer has since reserved the same seat again. How holds are stored or expired is undecided.
