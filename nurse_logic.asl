// Nurse BDI reasoning plans

!start.

+!start <-
    .print("Nurse BDI agent started");
    !nurse_cycle.

+!nurse_cycle <-
    .refresh_beliefs;
    !select_nurse_action;
    .wait(500);
    !nurse_cycle.

// Emergency plans have highest priority.

+!select_nurse_action
    : emergency & emergency_responding & not at_phone <-
    .move_to_phone.

+!select_nurse_action
    : emergency & emergency_responding & at_phone <-
    .call_staff.

+!select_nurse_action
    : emergency & waiting_for_instructions <-
    .wait_for_instructions.

// Scheduled medicine collection.

+!select_nurse_action
    : not emergency & medicine_due
      & not has_medicine & not at_medicine <-
    .move_to_medicine.

+!select_nurse_action
    : not emergency & medicine_due
      & not has_medicine & at_medicine <-
    .pickup_medicine.

// Patient discovery and medicine delivery.

+!select_nurse_action
    : not emergency & has_medicine & not patient_known <-
    .search_for_patient.

+!select_nurse_action
    : not emergency & has_medicine
      & patient_known & not at_patient <-
    .move_to_patient.

+!select_nurse_action
    : not emergency & has_medicine
      & patient_known & at_patient <-
    .deliver_medicine.

// No pending task.

+!select_nurse_action
    : not emergency & not medicine_due & not has_medicine <-
    .nurse_idle.