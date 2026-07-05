// Nurse BDI logic

!start.

+!start <-
    .print("Nurse BDI agent started");
    !nurse_cycle.

+!nurse_cycle <-
    .print("Nurse intention: execute nurse decision");
    !nurse_decision;
    .wait(500);
    !nurse_cycle.

+!nurse_decision <-
    .print("Plan: Python environment decides nurse action");
    .nurse_decision.
