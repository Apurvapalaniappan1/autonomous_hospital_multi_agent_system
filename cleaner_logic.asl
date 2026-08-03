// Cleaner BDI reasoning and communication plans

!start.

+!start <-
    .print("Cleaner BDI agent started");
    !cleaner_cycle.

+!cleaner_cycle <-
    .refresh_cleaner_beliefs;
    !select_cleaner_action;
    .wait(500);
    !cleaner_cycle.

// Announce a new reservation to both peer cleaners.

+assigned_tile(TileId)
    : two_peers & peer_one(PeerOne) & peer_two(PeerTwo) <-
    .send(PeerOne, tell, claimed_tile(TileId));
    .send(PeerTwo, tell, claimed_tile(TileId)).

// Deposit carried garbage when already at the trash station.

+!select_cleaner_action
    : at_trash & not load_empty <-
    .drop_garbage.

// A full cleaner must return to the trash station.

+!select_cleaner_action
    : load_full & not at_trash <-
    .move_to_trash.

// Collect garbage from the current tile.

+!select_cleaner_action
    : on_dirty_tile & not load_full <-
    .pickup_garbage.

// Continue toward an existing reservation.

+!select_cleaner_action
    : target_assigned & not on_dirty_tile
      & not load_full <-
    .move_to_cleaning_target.

// Reserve an unclaimed dirty tile.

+!select_cleaner_action
    : dirty_available & not target_assigned
      & not on_dirty_tile & not load_full <-
    .select_cleaning_target.

// Deposit a partial load when no dirty tiles remain.

+!select_cleaner_action
    : not dirty_available & load_one & not at_trash <-
    .move_to_trash.

// No pending work.

+!select_cleaner_action
    : not dirty_available & load_empty <-
    .cleaner_idle.