// Cleaner BDI logic

!start.

+!start <-
    .print("Cleaner BDI agent started");
    !cleaner_cycle.

+!cleaner_cycle <-
    .print("Cleaner intention: execute cleaner decision");
    !cleaner_decision;
    .wait(500);
    !cleaner_cycle.

+!cleaner_decision <-
    .print("Plan: Python environment decides cleaner action");
    .cleaner_decision.