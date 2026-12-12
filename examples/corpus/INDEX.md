# Scenario index

Run a case with `python -m examples.corpus GROUP/CASE` from the repository root. The first link opens the Python model. The second opens the source at the revision used for the port.

## transitions

| Case | Source | Steps |
| --- | --- | ---: |
| [`rescue-journal`](transitions.py#L123) | [Rescue journal](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L72-L132) | 5 |
| [`phase-changes`](transitions.py#L153) | [Phase changes](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L246-L270) | 3 |
| [`rescue-outcome`](transitions.py#L173) | [Alternative final states](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L380-L413) | 2 |
| [`enum-light`](transitions.py#L195) | [Traffic signal fault](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L459-L478) | 3 |
| [`multi-source`](transitions.py#L214) | [First matching destination](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L607-L624) | 3 |
| [`touch`](transitions.py#L234) | [Reentry and internal changes](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L626-L645) | 4 |
| [`queued-entry`](transitions.py#L269) | [Queue a second transition on entry](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L688-L739) | 1 |
| [`melt-attempts`](transitions.py#L297) | [Count unsuccessful heating attempts](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L842-L869) | 4 |
| [`guarded-loop`](transitions.py#L316) | [Guard the last edge of a cycle](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/tests/test_core.py#L1069-L1084) | 4 |
| [`coffee-walk`](transitions.py#L344) | [Caffeinated walking](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L1417-L1462) | 6 |
| [`parallel-reset`](transitions.py#L376) | [Exit two regions from one child](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L1561-L1587) | 3 |
| [`final-callback`](transitions.py#L413) | [Notify when the last region finishes](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L1611-L1657) | 3 |
| [`collector`](transitions.py#L454) | [Return from an embedded counter](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L1669-L1717) | 7 |
| [`entourage`](transitions.py#L470) | [Restart a departure timer](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/README.md#L2126-L2156) | 4 |
| [`dancer`](transitions.py#L501) | [Count completed dance sequences](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/examples/Playground.ipynb#L128-L155) | 4 |
| [`shuffle`](transitions.py#L525) | [Select a dynamic destination](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/examples/Frequently%20asked%20questions.ipynb#L450-L492) | 1 |
| [`boot-dependency`](transitions.py#L538) | [Wait for another machine to boot](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/examples/Frequently%20asked%20questions.ipynb#L727-L785) | 3 |
| [`provisioning`](transitions.py#L568) | [Recover from failed provisioning](https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c/examples/Playground.ipynb#L185-L223) | 12 |
| [`parallel-labels`](transitions.py#L589) | [Parallel label sequences](https://github.com/pytransitions/transitions-gui/blob/8cbb247d30ae0e8858eaaa3a91cb149922912860/examples/parallel.py#L14-L36) | 4 |
| [`building-door`](transitions.py#L617) | [Door lifecycle](https://github.com/pytransitions/transitions-gui/blob/8cbb247d30ae0e8858eaaa3a91cb149922912860/examples/multiple.py#L61-L79) | 4 |

## python-statemachine

| Case | Source | Steps |
| --- | --- | ---: |
| [`coffee-order`](python_statemachine.py#L137) | [Coffee pickup](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/machines/tutorial_coffee_order.py#L5-L13) | 3 |
| [`traffic-light`](python_statemachine.py#L147) | [Traffic light with shared events](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/reusing_transitions_machine.py#L29-L52) | 3 |
| [`campaign`](python_statemachine.py#L166) | [Campaign production](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/enum_campaign_machine.py#L17-L34) | 4 |
| [`air-conditioner`](python_statemachine.py#L198) | [Thermostat dead band](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/air_conditioner_machine.py#L24-L46) | 6 |
| [`partial-payments`](python_statemachine.py#L225) | [Split payments](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/order_control_machine.py#L13-L49) | 5 |
| [`guess-number`](python_statemachine.py#L252) | [Number guessing](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/guess_the_number_machine.py#L17-L57) | 3 |
| [`user-status`](python_statemachine.py#L274) | [Account verification and rescission](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/user_machine.py#L66-L92) | 5 |
| [`weighted-idle`](python_statemachine.py#L315) | [Weighted idle animations](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/weighted_idle_machine.py#L19-L41) | 5 |
| [`score-review`](python_statemachine.py#L340) | [Score threshold](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/README.md#L109-L138) | 1 |
| [`document`](python_statemachine.py#L363) | [Document revisions](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/README.md#L155-L175) | 4 |
| [`deployment`](python_statemachine.py#L391) | [Build and test join](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/README.md#L189-L212) | 2 |
| [`editor`](python_statemachine.py#L417) | [Restore the editor mode](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/README.md#L226-L244) | 3 |
| [`auto-counter`](python_statemachine.py#L445) | [Automatic completion at three](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/README.md#L260-L283) | 3 |
| [`legal-review`](python_statemachine.py#L475) | [Legal and technical review](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/sqlite_persistent_model_machine.py#L204-L229) | 3 |
| [`compound-quest`](python_statemachine.py#L513) | [Compound quest](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/statechart_compound_machine.py#L18-L42) | 4 |
| [`ring-power`](python_statemachine.py#L546) | [Cascading threshold checks](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/statechart_eventless_machine.py#L31-L57) | 3 |
| [`deep-history`](python_statemachine.py#L574) | [Restore a chamber inside a realm](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/statechart_history_machine.py#L87-L104) | 4 |
| [`fellowship`](python_statemachine.py#L610) | [Cross-region coordination](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/statechart_in_condition_machine.py#L18-L48) | 6 |
| [`three-fronts`](python_statemachine.py#L663) | [Three parallel fronts](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/statechart_parallel_machine.py#L17-L47) | 4 |
| [`beacons`](python_statemachine.py#L694) | [Beacon relay before the deadline](https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d/tests/examples/statechart_delayed_machine.py#L70-L132) | 1 |

## sismic

| Case | Source | Steps |
| --- | --- | ---: |
| [`elevator`](sismic.py#L431) | [Select floors and return to ground](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/elevator/elevator.yaml#L3-L52) | 3 |
| [`elevator-buttons`](sismic.py#L443) | [Emit a selection from four independent buttons](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/elevator/elevator_buttons.yaml#L7-L23) | 2 |
| [`forbidden-floor`](sismic.py#L451) | [Detect an arrival at the seventh floor](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/elevator/tester_elevator_7th_floor_never_reached.yaml#L3-L27) | 9 |
| [`return-deadline`](sismic.py#L463) | [Detect a missed ground-floor deadline](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/elevator/tester_elevator_moves_after_10s.yaml#L3-L34) | 4 |
| [`microwave`](sismic.py#L476) | [Load, program and interrupt a cooking cycle](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/microwave/microwave.yaml#L19-L110) | 10 |
| [`heating-start`](sismic.py#L495) | [Reject heating with an open door](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/microwave/heating_on_property.yaml#L5-L21) | 4 |
| [`heating-stop`](sismic.py#L508) | [Check the response deadline after opening the door](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/microwave/heating_off_property.yaml#L8-L32) | 6 |
| [`stopwatch`](sismic.py#L523) | [Keep counting during a lap display](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/stopwatch/stopwatch.yaml#L14-L49) | 6 |
| [`writer`](sismic.py#L538) | [Toggle nested formatting regions together](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/docs/examples/writer_options.yaml#L3-L56) | 3 |
| [`transient-hop`](sismic.py#L550) | [Skip an eventless intermediate state](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/simple.yaml#L5-L24) | 4 |
| [`composite`](sismic.py#L574) | [Handle clicks at different depths](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/composite.yaml#L5-L30) | 4 |
| [`shallow-history`](sismic.py#L609) | [Resume a paused three-state loop](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/history.yaml#L9-L40) | 5 |
| [`deep-history`](sismic.py#L643) | [Restore two interrupted parallel processes](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/deep_history.yaml#L9-L59) | 6 |
| [`parallel-reset`](sismic.py#L658) | [Reset one region and advance the other](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/parallel.yaml#L7-L56) | 3 |
| [`nested-parallel`](sismic.py#L679) | [Advance four nested regions on different events](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/nested_parallel.yaml#L6-L90) | 3 |
| [`parallel-final`](sismic.py#L704) | [Finish parallel regions independently](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/final.yaml#L6-L44) | 3 |
| [`timer-chain`](sismic.py#L726) | [Advance through consecutive deadlines](https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/tests/yaml/timer.yaml#L5-L24) | 3 |

## automat

| Case | Source | Steps |
| --- | --- | ---: |
| [`food-slot`](automat.py#L47) | [Restock a vending slot](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/automat_example.py#L34-L119) | 4 |
| [`payment`](automat.py#L78) | [Retry a card purchase](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/automat_card.py#L69-L116) | 3 |
| [`brewer`](automat.py#L116) | [Remember coffee beans](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/io_coffee_example.py#L24-L48) | 2 |
| [`ready-check`](automat.py#L147) | [Wait for all brewing supplies](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/coffee_expanded.py#L117-L174) | 5 |
| [`garage`](automat.py#L186) | [Stop the garage motor at each sensor](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/garage_door.py#L67-L95) | 4 |
| [`remote`](automat.py#L217) | [Ignore a second remote while opening](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/garage_door_security.py#L75-L122) | 5 |
| [`switch`](automat.py#L251) | [Read the power state](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/lightswitch.py#L9-L49) | 4 |
| [`turnstile`](automat.py#L282) | [Refuse an unpaid turn](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/turnstile_typified.py#L25-L39) | 3 |
| [`connector`](automat.py#L307) | [Send while disconnected](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/dont_get_state.py#L23-L41) | 1 |
| [`serialize`](automat.py#L323) | [Serialize optional state data](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/serialize_machine.py#L23-L46) | 4 |
| [`feedback`](automat.py#L359) | [Defer a nested behavior](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/docs/examples/feedback_debugging.py#L13-L30) | 1 |
| [`counter`](automat.py#L381) | [Reset the counter on each start](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/src/automat/_test/test_type_based.py#L114-L138) | 7 |
| [`data-factory`](automat.py#L415) | [Change the meaning of value](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/src/automat/_test/test_type_based.py#L184-L221) | 6 |
| [`reentrancy`](automat.py#L455) | [Queue work for the destination state](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/src/automat/_test/test_type_based.py#L267-L308) | 1 |
| [`alternate`](automat.py#L477) | [Resume with an alternate initial state](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/src/automat/_test/test_type_based.py#L392-L436) | 1 |
| [`independent`](automat.py#L507) | [Two machines on one instance](https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/src/automat/_test/test_methodical.py#L119-L159) | 2 |

## statesman

| Case | Source | Steps |
| --- | --- | ---: |
| [`process`](statesman.py#L247) | [Run a command and chain termination after stop](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L46-L112) | 3 |
| [`abort`](statesman.py#L267) | [Abort from any active state](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L391-L428) | 4 |
| [`active-check`](statesman.py#L275) | [Reenter whichever state is active](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L410-L420) | 5 |
| [`refused-run`](statesman.py#L289) | [Keep a process in startup when its guard fails](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L465-L485) | 2 |
| [`process-arguments`](statesman.py#L309) | [Pass different payloads at each stage](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L538-L581) | 3 |
| [`analysis-history`](statesman.py#L335) | [Record the analysis state sequence](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L675-L705) | 4 |
| [`request-sources`](statesman.py#L352) | [Enforce the optimizer request source list](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/README.md#L726-L762) | 2 |
| [`entry-payload`](statesman.py#L367) | [Deliver parameters to a state entry handler](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L248-L260) | 1 |
| [`internal-vs-self`](statesman.py#L383) | [Compare an internal update with self-reentry](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L263-L318) | 2 |
| [`finish-results`](statesman.py#L409) | [Expose a transition callback result](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L328-L356) | 1 |
| [`initial-entry`](statesman.py#L427) | [Permit direct entry only during initialization](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L584-L594) | 2 |
| [`reset-cycle`](statesman.py#L446) | [Cycle between programmatically registered states](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L678-L702) | 3 |
| [`guard-order`](statesman.py#L462) | [Stop evaluating guards at the first refusal](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L987-L998) | 2 |
| [`callback-order`](statesman.py#L481) | [Track termination, stopped entry and the after-event hook](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L1158-L1193) | 1 |
| [`sequence`](statesman.py#L501) | [Consume a fixed queue of lifecycle operations](https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/statesman_test.py#L1355-L1403) | 6 |
| [`servo-description`](statesman.py#L516) | [Receive a connected servo’s description](https://github.com/opsani/servox/blob/6e3d2223150bd329dccf9555fdc2ab0e2adfac0b/tests/fake.py#L110-L188) | 4 |
| [`servo-progress`](statesman.py#L533) | [Accept incremental measurements and reject regressions](https://github.com/opsani/servox/blob/6e3d2223150bd329dccf9555fdc2ab0e2adfac0b/tests/fake.py#L157-L213) | 4 |
| [`servo-recovery`](statesman.py#L558) | [Fail an adjustment, reset and finish a second attempt](https://github.com/opsani/servox/blob/6e3d2223150bd329dccf9555fdc2ab0e2adfac0b/tests/fake.py#L218-L256) | 6 |

## django-fsm

| Case | Source | Steps |
| --- | --- | ---: |
| [`application`](django_fsm.py#L37) | [Route a student application through two approvals](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/models.py#L5-L35) | 8 |
| [`content`](django_fsm.py#L61) | [Require both a title and body](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/README.rst#L109-L117) | 2 |
| [`score`](django_fsm.py#L80) | [Return a task decision](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/README.rst#L162-L168) | 1 |
| [`publication`](django_fsm.py#L97) | [Block approval and remove from any state](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_fsm__basics.py#L16-L40) | 4 |
| [`notify`](django_fsm.py#L122) | [Notify without changing publication state](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/models.py#L94-L109) | 4 |
| [`trash`](django_fsm.py#L145) | [Dispatch a nested transition during trash](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_fsm__advanced.py#L20-L48) | 4 |
| [`restore`](django_fsm.py#L165) | [Check who can restore a post](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/models.py#L89-L123) | 2 |
| [`zero`](django_fsm.py#L184) | [Preserve a zero-valued state](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_fsm__basics__zero_target.py#L5-L20) | 2 |
| [`staff`](django_fsm.py#L203) | [Explain a denied review removal](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_fsm__permissions.py#L10-L25) | 2 |
| [`review`](django_fsm.py#L214) | [Resolve the target before observing the review](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_fsm__dynamic_target.py#L96-L115) | 1 |
| [`failures`](django_fsm.py#L237) | [Keep the source or enter an error state](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_exception_transitions.py#L8-L18) | 2 |
| [`moderation`](django_fsm.py#L252) | [Route a private post to moderators](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_multi_resultstate.py#L7-L21) | 2 |
| [`submission`](django_fsm.py#L277) | [Choose the review queue by submitter](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_multidecorators.py#L7-L18) | 1 |
| [`exclude-target`](django_fsm.py#L298) | [Allow removal only once](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_transition_all_except_target.py#L6-L31) | 3 |
| [`metamorphosis`](django_fsm.py#L324) | [Change insect behavior after cocooning](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_state_transitions.py#L6-L46) | 3 |
| [`save-hook`](django_fsm.py#L340) | [Persist a report after successful transitions](https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/tests/testapp/tests/test_fsm__model.py#L7-L36) | 3 |

## prefect

| Case | Source | Steps |
| --- | --- | ---: |
| [`cleanup-approval`](prefect.py#L105) | [Review retention candidates](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/ai_database_cleanup_with_approval.py#L195-L260) | 2 |
| [`resume-on-merge`](prefect.py#L137) | [Reschedule a failed run after a merge](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/resume_flow_run_on_pr_merge.py#L61-L98) | 5 |
| [`gpu-slot`](prefect.py#L178) | [Limit inference per worker](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/per_worker_task_concurrency.py#L81-L120) | 5 |
| [`devto-pages`](prefect.py#L213) | [Collect three article pages before export](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/run_api_sourced_etl.py#L125-L154) | 5 |
| [`dbt-build`](prefect.py#L237) | [Order dbt commands](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/run_dbt_with_prefect.py#L229-L257) | 7 |
| [`asset-lineage`](prefect.py#L264) | [Materialize processed data and analytics](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/atproto_dashboard_with_prefect_assets.py#L73-L183) | 3 |
| [`analyst-tools`](prefect.py#L303) | [Inspect the dataset before analysis](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/examples/ai_data_analyst_with_pydantic_ai.py#L172-L267) | 7 |
| [`http-retry`](prefect.py#L335) | [Classify HTTP failures before retrying](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/how-to-guides/workflows/retries.mdx#L101-L137) | 3 |
| [`failure-hook`](prefect.py#L356) | [Notify Slack after retries run out](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/how-to-guides/workflows/state-change-hooks.mdx#L26-L62) | 3 |
| [`task-dependencies`](prefect.py#L377) | [Wait for independent upstream tasks](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/how-to-guides/workflows/run-work-concurrently.mdx#L326-L359) | 5 |
| [`partial-batch`](prefect.py#L399) | [Keep successes from a mixed batch](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/how-to-guides/workflows/run-work-concurrently.mdx#L361-L401) | 5 |
| [`model-grid`](prefect.py#L423) | [Select the best model across datasets](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/how-to-guides/workflows/run-work-concurrently.mdx#L463-L490) | 6 |
| [`cache-excludes-debug`](prefect.py#L454) | [Reuse cached results across debug settings](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/how-to-guides/workflows/cache-workflow-steps.mdx#L78-L99) | 4 |
| [`shirt-order`](prefect.py#L486) | [Pause again after invalid input](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/advanced/interactive.mdx#L303-L330) | 2 |
| [`greeter-mailbox`](prefect.py#L505) | [Wait for a greeter and exchange messages](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/advanced/interactive.mdx#L699-L758) | 5 |
| [`quality-rollback`](prefect.py#L535) | [Compensate a failed file quality check](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/advanced/transactions.mdx#L42-L78) | 3 |
| [`transaction-key`](prefect.py#L562) | [Skip a committed download](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/advanced/transactions.mdx#L274-L304) | 4 |
| [`returned-states`](prefect.py#L590) | [Propagate a failed task in returned states](https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/docs/v3/concepts/states.mdx#L214-L231) | 2 |

## langgraph

| Case | Source | Steps |
| --- | --- | ---: |
| [`adaptive-rag`](langgraph.py#L106) | [Route a question and grade generated answers](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/examples/rag/langgraph_adaptive_rag.ipynb#L746-L781) | 8 |
| [`agentic-rag`](langgraph.py#L137) | [Let an agent decide whether to retrieve](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/examples/rag/langgraph_agentic_rag.ipynb#L417-L444) | 6 |
| [`corrective-rag`](langgraph.py#L160) | [Supplement weak documents with a web search](https://github.com/langchain-ai/langgraph/blob/288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/examples/rag/langgraph_crag.ipynb#L531-L543) | 5 |
| [`plan-execute`](langgraph.py#L183) | [Revise a plan after each step](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/plan-and-execute/plan-and-execute.ipynb#L382-L446) | 5 |
| [`rewoo`](langgraph.py#L210) | [Collect tool evidence before solving](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/rewoo/rewoo.ipynb#L360-L421) | 4 |
| [`llm-compiler`](langgraph.py#L231) | [Replan when the joiner requests more work](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/llm-compiler/LLMCompiler.ipynb#L1154-L1174) | 4 |
| [`code-check`](langgraph.py#L250) | [Stop code generation after three attempts](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/code_assistant/langgraph_code_assistant.ipynb#L398-L592) | 6 |
| [`usaco-repair`](langgraph.py#L269) | [Reuse retrieved examples after a failed solution](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/usaco/usaco.ipynb#L1037-L1053) | 6 |
| [`collaboration`](langgraph.py#L292) | [Pass work between a researcher and a chart generator](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/multi_agent/multi-agent-collaboration.ipynb#L182-L270) | 4 |
| [`hotel-assistant`](langgraph.py#L315) | [Delegate a hotel request and return control](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/customer-support/customer-support.ipynb#L3671-L3820) | 7 |
| [`web-voyager`](langgraph.py#L346) | [Update the browser scratchpad after a tool call](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/web-navigation/web_voyager.ipynb#L660-L698) | 5 |
| [`prompt-gathering`](langgraph.py#L382) | [Generate a prompt after gathering requirements](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/chatbots/information-gather-prompting.ipynb#L232-L291) | 4 |
| [`extraction-repair`](langgraph.py#L402) | [Repair invalid structured output](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/extraction/retries.ipynb#L283-L314) | 6 |
| [`simulated-customer`](langgraph.py#L426) | [End a simulated conversation](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/chatbot-simulation-evaluation/agent-simulation-evaluation.ipynb#L312-L366) | 4 |
| [`reflection`](langgraph.py#L443) | [Alternate generation with critique](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/reflection/reflection.ipynb#L348-L365) | 7 |
| [`reflexion`](langgraph.py#L466) | [Revise a draft with tool evidence](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/reflexion/reflexion.ipynb#L424-L459) | 7 |
| [`self-discover`](langgraph.py#L490) | [Adapt reasoning modules to a task](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/self-discover/self-discover.ipynb#L181-L221) | 4 |
| [`taxonomy`](langgraph.py#L515) | [Revise a taxonomy across minibatches](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/tnt-llm/tnt-llm.ipynb#L495-L521) | 6 |
| [`language-tree-search`](langgraph.py#L539) | [Bound expansion by solution status and height](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/lats/lats.ipynb#L686-L713) | 3 |
| [`tree-of-thoughts`](langgraph.py#L551) | [Prune low-scoring candidates](https://github.com/langchain-ai/langgraph/blob/23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/tot/tot.ipynb#L324-L416) | 6 |

## wild

| Case | Source | Steps |
| --- | --- | ---: |
| [`twisted`](wild.py#L51) | [Twisted reconnect and restart](https://github.com/twisted/twisted/blob/2fb7adb98a4bd2f704964eb76dacb284f3bf3c3c/src/twisted/application/_client_service.py#L323-L416) | 7 |
| [`oscar`](wild.py#L78) | [Django Oscar order and line statuses](https://github.com/django-oscar/django-oscar/blob/4890ee2a01465c6a4cf0b69302081606b1ee9eac/sandbox/settings.py#L394-L407) | 4 |
| [`h11`](wild.py#L105) | [h11 streaming request](https://github.com/python-hyper/h11/blob/62c5068c971579d61fa1b55373390e12f25fd856/h11/_state.py#L196-L204) | 5 |
| [`h2`](wild.py#L127) | [HTTP/2 endpoint role](https://github.com/python-hyper/h2/blob/a837277995ed2a1b0f58ae52114762509a29cac8/src/h2/connection.py#L131-L248) | 4 |
| [`wsproto`](wild.py#L152) | [wsproto close handshake](https://github.com/python-hyper/wsproto/blob/5e0685d0740ec30716897442f336de1118f5f40a/src/wsproto/connection.py#L92-L192) | 2 |
| [`websockets`](wild.py#L168) | [WebSocket shutdown after EOF](https://github.com/python-websockets/websockets/blob/52b100c233e58fd063a744d3eb0ad642ed2c10cc/src/websockets/protocol.py#L640-L731) | 2 |
| [`starlette`](wild.py#L186) | [Starlette ASGI denial response](https://github.com/Kludex/starlette/blob/3b1f01ec1e1900837158b08651377a41d25e9817/starlette/websockets.py#L68-L102) | 3 |
| [`aioice`](wild.py#L214) | [ICE candidate pair retry](https://github.com/aiortc/aioice/blob/72fb5d4383e1b991383ff8e89c76f220e17d298c/src/aioice/ice.py#L1016-L1151) | 6 |
| [`aiortc`](wild.py#L238) | [WebRTC offer and answer](https://github.com/aiortc/aiortc/blob/e4fe0c627ccbd453886af5172a2220d4c0af7fbd/src/aiortc/rtcpeerconnection.py#L990-L1168) | 4 |
| [`mqtt`](wild.py#L258) | [Paho asynchronous connect](https://github.com/eclipse-paho/paho.mqtt.python/blob/e3eab734a576e68c224f71b06e96368b17c205ff/src/paho/mqtt/client.py#L1509-L1684) | 4 |
| [`asyncpg`](wild.py#L279) | [PostgreSQL transaction failure](https://github.com/MagicStack/asyncpg/blob/13b01910da3fe01b8241c31cc86eccb1301a2d39/asyncpg/transaction.py#L137-L211) | 2 |
| [`sqlalchemy`](wild.py#L301) | [SQLAlchemy session transaction](https://github.com/sqlalchemy/sqlalchemy/blob/c3c8a1f40d787ae9e693de7130454f491589daf9/lib/sqlalchemy/orm/session.py#L1398-L1524) | 2 |
| [`rq`](wild.py#L328) | [Redis Queue deferred retry](https://github.com/rq/rq/blob/b157f6d24f1126406f5d04e69e08650a9bfbc80c/rq/job.py#L1511-L1758) | 5 |
| [`celery`](wild.py#L350) | [Celery out-of-order task events](https://github.com/celery/celery/blob/72e1579830b3a475ae17a9109dab4a6fbb095adb/celery/events/state.py#L268-L339) | 8 |
| [`circuitbreaker`](wild.py#L376) | [Circuit breaker failure threshold](https://github.com/fabfuel/circuitbreaker/blob/2593c9a619dfa167e5aebc526a425768b80a2367/circuitbreaker.py#L218-L253) | 6 |
| [`pybreaker`](wild.py#L402) | [PyBreaker recovery threshold](https://github.com/danielfm/pybreaker/blob/2b0b965fcfc7705ca9a776c614ea6cb3ec3fe783/src/pybreaker/__init__.py#L818-L898) | 6 |
| [`botocore`](wild.py#L428) | [Botocore waiter budget](https://github.com/boto/botocore/blob/6fef750439c40925c6eb527933ebfa1def1fbf05/botocore/waiter.py#L338-L394) | 3 |
| [`tenacity`](wild.py#L440) | [Tenacity retry loop](https://github.com/jd/tenacity/blob/72a0d432ffbd14ef7f5d8d41798a3c296db53cfd/tenacity/__init__.py#L423-L509) | 3 |
| [`httpx`](wild.py#L465) | [HTTPX raw response consumption](https://github.com/encode/httpx/blob/e347fb5e93b91f7cf63a575f595f33db8d90fe20/httpx/_models.py#L928-L973) | 5 |
| [`anyio`](wild.py#L491) | [AnyIO drain after last sender closes](https://github.com/agronholm/anyio/blob/ab0a88f80c7cb4c0e55b7c30ecb8f998b16f3f75/src/anyio/streams/memory.py#L92-L114) | 3 |
