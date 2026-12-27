# CHANGELOG

<!-- version list -->

## v0.45.11 (2026-12-27)

### Bug Fixes

- Print a clear CLI error for a damaged token file
  ([#263](https://github.com/MartinHjelmare/aiohomeconnect/pull/263),
  [`6a3b7c2`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6a3b7c2cf60fcd133a39cf89ad3e5ccc875e51d0))


## v0.45.10 (2026-12-27)

### Bug Fixes

- Tell the CLI user to authorize again after a refused refresh token
  ([#262](https://github.com/MartinHjelmare/aiohomeconnect/pull/262),
  [`2d61143`](https://github.com/MartinHjelmare/aiohomeconnect/commit/2d6114380217d6da44ee7b87442a8cad58add866))


## v0.45.9 (2026-12-27)

### Bug Fixes

- Print user input in the CLI without console markup
  ([#261](https://github.com/MartinHjelmare/aiohomeconnect/pull/261),
  [`af1738a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/af1738a10ea002565dcb34e4a94e0102b20a6576))


## v0.45.8 (2026-12-27)

### Bug Fixes

- Print a clear CLI error for a missing token or a failed token refresh
  ([#260](https://github.com/MartinHjelmare/aiohomeconnect/pull/260),
  [`84943e6`](https://github.com/MartinHjelmare/aiohomeconnect/commit/84943e69f7d0aeea682f57a659e9408d933eec6e))


## v0.45.7 (2026-12-27)

### Bug Fixes

- End a CLI command with exit code 1 after a library error
  ([#259](https://github.com/MartinHjelmare/aiohomeconnect/pull/259),
  [`960b6c0`](https://github.com/MartinHjelmare/aiohomeconnect/commit/960b6c0e350478969a036fba40fe7eaad49d7b69))


## v0.45.6 (2026-12-27)

### Bug Fixes

- Check the state value in the CLI command authorize
  ([#258](https://github.com/MartinHjelmare/aiohomeconnect/pull/258),
  [`6caabfe`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6caabfe3bb91d18bb462b0419930e15931866cac))


## v0.45.5 (2026-12-26)

### Bug Fixes

- Do not print the tokens in the CLI command authorize
  ([#257](https://github.com/MartinHjelmare/aiohomeconnect/pull/257),
  [`a01333a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a01333ad279e877986981facb678b624dbc4c0b5))


## v0.45.4 (2026-12-26)

### Bug Fixes

- Close the HTTP clients of the CLI
  ([#256](https://github.com/MartinHjelmare/aiohomeconnect/pull/256),
  [`3b88a27`](https://github.com/MartinHjelmare/aiohomeconnect/commit/3b88a2754cdd1d477643f317980f240c408d22cc))


## v0.45.3 (2026-12-26)

### Bug Fixes

- Print all library errors in the CLI without a traceback
  ([#255](https://github.com/MartinHjelmare/aiohomeconnect/pull/255),
  [`39d638e`](https://github.com/MartinHjelmare/aiohomeconnect/commit/39d638e4a712a77b5d5564317983c67e799c0dab))


## v0.45.2 (2026-12-26)

### Bug Fixes

- Close the event stream connection when the generator closes
  ([#253](https://github.com/MartinHjelmare/aiohomeconnect/pull/253),
  [`2d1242f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/2d1242f5715a249a29b9af582200766c1004af7e))

- Declare rich as a dependency of the cli extra
  ([#252](https://github.com/MartinHjelmare/aiohomeconnect/pull/252),
  [`69fea0a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/69fea0a29846304b2c9d645ccce2592cf4fd5446))


## v0.45.1 (2026-12-26)

### Bug Fixes

- Remove the custom repr of HomeConnectApiError
  ([#249](https://github.com/MartinHjelmare/aiohomeconnect/pull/249),
  [`b884e16`](https://github.com/MartinHjelmare/aiohomeconnect/commit/b884e1671ded9de45dbd0fe8444ed8b3174ab91c))

### Documentation

- Correct the docstring of HomeConnectRequestError
  ([#246](https://github.com/MartinHjelmare/aiohomeconnect/pull/246),
  [`fd7b157`](https://github.com/MartinHjelmare/aiohomeconnect/commit/fd7b157f842aafd4017e54e761112d1515da2ca7))

- Write the usage documentation ([#245](https://github.com/MartinHjelmare/aiohomeconnect/pull/245),
  [`e56f336`](https://github.com/MartinHjelmare/aiohomeconnect/commit/e56f336eb780dacd78c4547441fa727d34ef6bda))

### Performance Improvements

- Look up the event type once for each event
  ([#247](https://github.com/MartinHjelmare/aiohomeconnect/pull/247),
  [`4e9c0ee`](https://github.com/MartinHjelmare/aiohomeconnect/commit/4e9c0ee0d99724bfaa65092d91e7886b3ab40d66))


## v0.45.0 (2026-12-26)

### Features

- Export all public models and errors from aiohomeconnect.model
  ([#243](https://github.com/MartinHjelmare/aiohomeconnect/pull/243),
  [`a04574a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a04574a9fce78f089c0edf50c6bc422eb10156df))


## v0.44.1 (2026-12-26)

### Bug Fixes

- Raise ConflictError for a conflict in get_all_programs
  ([#242](https://github.com/MartinHjelmare/aiohomeconnect/pull/242),
  [`0a8885a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0a8885aaae122b0fae90a2d6f391ec0441245adc))


## v0.44.0 (2026-12-26)

### Bug Fixes

- Make API errors hashable ([#241](https://github.com/MartinHjelmare/aiohomeconnect/pull/241),
  [`bb36824`](https://github.com/MartinHjelmare/aiohomeconnect/commit/bb36824a21733d9c5d202a8e63c66fe687f65860))

- Raise HomeConnectResponseError for an invalid success response body
  ([#236](https://github.com/MartinHjelmare/aiohomeconnect/pull/236),
  [`b34b980`](https://github.com/MartinHjelmare/aiohomeconnect/commit/b34b98074cd7eaa79913ad080bea1bf1a95a4223))

- Raise HomeConnectResponseError for invalid event data in the event stream
  ([#237](https://github.com/MartinHjelmare/aiohomeconnect/pull/237),
  [`63631f2`](https://github.com/MartinHjelmare/aiohomeconnect/commit/63631f238b0470ce1bfca8a7e8197a8a5b82cde6))

### Features

- Add raw_key to the option and program models
  ([#238](https://github.com/MartinHjelmare/aiohomeconnect/pull/238),
  [`4678e4f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/4678e4f0a6683e44ee1ee93bddd6c91cd1f6e331))

- Add the HTTP status code to API errors
  ([#239](https://github.com/MartinHjelmare/aiohomeconnect/pull/239),
  [`0531eb7`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0531eb77a1d34c664b40a5a5a5c8a658fbad3d34))

### Performance Improvements

- Skip the response body decode when debug logging is off
  ([#235](https://github.com/MartinHjelmare/aiohomeconnect/pull/235),
  [`ca3f06c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/ca3f06c3d96ec4e97fc156aa91082c231293e0ee))


## v0.43.4 (2026-12-26)

### Bug Fixes

- Keep decimals in min, max and stepsize constraints
  ([#233](https://github.com/MartinHjelmare/aiohomeconnect/pull/233),
  [`80505d4`](https://github.com/MartinHjelmare/aiohomeconnect/commit/80505d4dd89a9a09755903a006371f018c3259d9))


## v0.43.3 (2026-12-26)

### Bug Fixes

- Send displayvalue key for options in requests
  ([#229](https://github.com/MartinHjelmare/aiohomeconnect/pull/229),
  [`fc42f32`](https://github.com/MartinHjelmare/aiohomeconnect/commit/fc42f326c9fe93904df9b75ec99dae1e7086c71f))


## v0.43.2 (2026-12-26)

### Bug Fixes

- Send the list as the body of set_settings and put_commands
  ([#228](https://github.com/MartinHjelmare/aiohomeconnect/pull/228),
  [`62f2a37`](https://github.com/MartinHjelmare/aiohomeconnect/commit/62f2a37d1c9280776b994444cc2c1504461bd94e))


## v0.43.1 (2026-12-26)

### Bug Fixes

- Set retry_after on event stream rate limit errors
  ([#227](https://github.com/MartinHjelmare/aiohomeconnect/pull/227),
  [`3948fb2`](https://github.com/MartinHjelmare/aiohomeconnect/commit/3948fb26701fc8bc918287b2007ffeba279e7816))


## v0.43.0 (2026-11-10)

### Features

- Add china endpoints ([#215](https://github.com/MartinHjelmare/aiohomeconnect/pull/215),
  [`a50a5b1`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a50a5b14eef2a35d139cd82d827a2a24a7d1fcd3))


## v0.42.0 (2026-11-06)

### Bug Fixes

- Replace cooktop for hob ([#212](https://github.com/MartinHjelmare/aiohomeconnect/pull/212),
  [`a0c1092`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a0c10924bd7095016d0be086810040885f85a451))

### Features

- Change HomeAppliance type field to use ApplianceType enum
  ([#213](https://github.com/MartinHjelmare/aiohomeconnect/pull/213),
  [`42d5bce`](https://github.com/MartinHjelmare/aiohomeconnect/commit/42d5bcefcc5a8a54d83464066652b8b984794069))

### Breaking Changes

- `ApplianceType.COOKTOP` is no longer available.


## v0.41.0 (2026-11-02)

### Features

- Signal connection established on event stream
  ([#208](https://github.com/MartinHjelmare/aiohomeconnect/pull/208),
  [`98b4bc4`](https://github.com/MartinHjelmare/aiohomeconnect/commit/98b4bc4a0393ffea6a48a1b12711dd65316ff446))

### Breaking Changes

- The stream_all_events and stream_events methods may now yield None values.


## v0.40.1 (2026-11-02)

### Bug Fixes

- **client**: Handle error responses without a JSON error object
  ([#207](https://github.com/MartinHjelmare/aiohomeconnect/pull/207),
  [`50a1e6a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/50a1e6ac40112a08ec4a18a38862b7f778d02f44))


## v0.40.0 (2026-11-02)

### Features

- **model**: Add cooktop option keys
  ([#203](https://github.com/MartinHjelmare/aiohomeconnect/pull/203),
  [`9f8b46f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9f8b46fd9c7022ff3dbddf2f809f6e7ff5da9d30))


## v0.39.1 (2026-08-11)

### Bug Fixes

- Return image bytes ([#183](https://github.com/MartinHjelmare/aiohomeconnect/pull/183),
  [`bafdedd`](https://github.com/MartinHjelmare/aiohomeconnect/commit/bafdedda0eeee15599a61c584b1f83c7befde8f9))


## v0.39.0 (2026-07-30)

### Bug Fixes

- Image model ([#172](https://github.com/MartinHjelmare/aiohomeconnect/pull/172),
  [`cefa175`](https://github.com/MartinHjelmare/aiohomeconnect/commit/cefa175160fedd9c165e38bbd782580ad4f77800))

### Features

- Add appliance types enumeration
  ([#173](https://github.com/MartinHjelmare/aiohomeconnect/pull/173),
  [`1f19314`](https://github.com/MartinHjelmare/aiohomeconnect/commit/1f19314b44ac22af8b00c704d3482f91e0b49e68))

- Mapped keys ([#171](https://github.com/MartinHjelmare/aiohomeconnect/pull/171),
  [`00efbb0`](https://github.com/MartinHjelmare/aiohomeconnect/commit/00efbb06401d4e677957a9015a325c1744fc2cd3))


## v0.38.0 (2026-06-09)

### Features

- New keys june 2026 ([#165](https://github.com/MartinHjelmare/aiohomeconnect/pull/165),
  [`0710130`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0710130464d37f1492c8d4c2468423d06a1afbeb))


## v0.37.0 (2026-06-08)

### Bug Fixes

- Correct Calc N Clean typos ([#169](https://github.com/MartinHjelmare/aiohomeconnect/pull/169),
  [`a74f42a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a74f42a3be4f16f3f108033bd1c80255fa830929))

### Breaking Changes

- The enum member names of the following event keys were changed:
  CONSUMER_PRODUCTS_COFFEE_MAKER_EVENT_CALC_N_CLEAN_IN10CUPS,
  CONSUMER_PRODUCTS_COFFEE_MAKER_EVENT_CALC_N_CLEAN_IN15CUPS,
  CONSUMER_PRODUCTS_COFFEE_MAKER_EVENT_CALC_N_CLEAN_IN20CUPS,
  CONSUMER_PRODUCTS_COFFEE_MAKER_EVENT_CALC_N_CLEAN_IN5CUPS


## v0.36.1 (2026-06-03)

### Bug Fixes

- Use float instead of int for retry_after
  ([#164](https://github.com/MartinHjelmare/aiohomeconnect/pull/164),
  [`2aab395`](https://github.com/MartinHjelmare/aiohomeconnect/commit/2aab39592c7c16eb5893c8270135e4301e25b0ae))


## v0.36.0 (2026-04-11)

### Features

- Add new laundry related options
  ([#150](https://github.com/MartinHjelmare/aiohomeconnect/pull/150),
  [`39927e5`](https://github.com/MartinHjelmare/aiohomeconnect/commit/39927e5a74e442d8262a399e61ef9408a50c763f))


## v0.35.0 (2026-04-10)

### Features

- Add setpoint temperature option for air conditioner
  ([#149](https://github.com/MartinHjelmare/aiohomeconnect/pull/149),
  [`584e423`](https://github.com/MartinHjelmare/aiohomeconnect/commit/584e423907d77f1f7807331659fe928763339e24))

### Breaking Changes

- Adjust the names of two event options:
  `HEATING_VENTILATION_AIR_CONDITIONING_AIR_CONDITIONER_FAN_SPEED_MODE` was changed to
  `HEATING_VENTILATION_AIR_CONDITIONING_AIR_CONDITIONER_OPTION_FAN_SPEED_MODE`, and
  `HEATING_VENTILATION_AIR_CONDITIONING_AIR_CONDITIONER_FAN_SPEED_PERCENTAGE` was changed to
  `HEATING_VENTILATION_AIR_CONDITIONING_AIR_CONDITIONER_OPTION_FAN_SPEED_PERCENTAGE`


## v0.34.0 (2026-04-07)

### Features

- Add new programs related to CoffeeMaker appliance type
  ([#144](https://github.com/MartinHjelmare/aiohomeconnect/pull/144),
  [`b268a5c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/b268a5ca0cfc8507ce213a05c940bc6274aadf40))


## v0.33.0 (2026-03-19)

### Features

- Add 3d hot air and grill programs
  ([#138](https://github.com/MartinHjelmare/aiohomeconnect/pull/138),
  [`a9995de`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a9995de11d76fe8cc746642e630fb2b8ed1c014d))


## v0.32.0 (2026-03-16)

### Features

- Add bread baking and dough proving program keys
  ([#137](https://github.com/MartinHjelmare/aiohomeconnect/pull/137),
  [`6907531`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6907531c5b0cdea0dda4d0c48a406f2602701c95))


## v0.31.0 (2026-03-06)

### Chores

- Require Python 3.13 ([#136](https://github.com/MartinHjelmare/aiohomeconnect/pull/136),
  [`bb81249`](https://github.com/MartinHjelmare/aiohomeconnect/commit/bb81249c30778c811a6ef46a2d126416f7e7226b))

### Breaking Changes

- Drop support for Python 3.11 and 3.12


## v0.30.0 (2026-03-02)

### Features

- Add favorite 001 program key ([#133](https://github.com/MartinHjelmare/aiohomeconnect/pull/133),
  [`9d7289e`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9d7289e1f787e1fddd76f7a890c227e4a85173a3))


## v0.29.0 (2026-03-02)

### Features

- Add some new common options ([#132](https://github.com/MartinHjelmare/aiohomeconnect/pull/132),
  [`f8e0efe`](https://github.com/MartinHjelmare/aiohomeconnect/commit/f8e0efe0e0f92fa444264764092c4172a79c8c20))


## v0.28.0 (2026-01-07)

### Features

- Add "Intensive Fixed Zone" dishwasher program
  ([#128](https://github.com/MartinHjelmare/aiohomeconnect/pull/128),
  [`68ac231`](https://github.com/MartinHjelmare/aiohomeconnect/commit/68ac231e35dcde0957f411af6280d07793892a30))


## v0.27.0 (2026-01-05)

### Features

- Add hot air gentle program ([#127](https://github.com/MartinHjelmare/aiohomeconnect/pull/127),
  [`37f27af`](https://github.com/MartinHjelmare/aiohomeconnect/commit/37f27afdb4d775e04dddb99dafd689859a155987))


## v0.26.0 (2025-12-22)

### Features

- Add resource forecast options ([#123](https://github.com/MartinHjelmare/aiohomeconnect/pull/123),
  [`fe8c074`](https://github.com/MartinHjelmare/aiohomeconnect/commit/fe8c074e0413f45a332f4ca0a4cf5a4f011927c7))


## v0.25.0 (2025-12-22)

### Features

- Add steam program ([#122](https://github.com/MartinHjelmare/aiohomeconnect/pull/122),
  [`6bb7629`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6bb762902d68b1f4cc069fc15f2535e92fdf52a8))


## v0.24.0 (2025-12-01)

### Features

- Add new washer machine programs
  ([#113](https://github.com/MartinHjelmare/aiohomeconnect/pull/113),
  [`babd2ee`](https://github.com/MartinHjelmare/aiohomeconnect/commit/babd2ee07c4e33b0eeea39b3e45b62f55088f1e5))


## v0.23.1 (2025-11-12)

### Bug Fixes

- Allow None values at event model
  ([#110](https://github.com/MartinHjelmare/aiohomeconnect/pull/110),
  [`0307a54`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0307a54f5cacf2ed94b8afb7715c940a4f520b11))


## v0.23.0 (2025-10-27)

### Features

- Add intelligent program ([#108](https://github.com/MartinHjelmare/aiohomeconnect/pull/108),
  [`e3f8282`](https://github.com/MartinHjelmare/aiohomeconnect/commit/e3f8282e772dbe38519f8cd42520535cda7c7397))


## v0.22.0 (2025-10-15)

### Features

- Add more washer options and stop program event
  ([#107](https://github.com/MartinHjelmare/aiohomeconnect/pull/107),
  [`5ad11fe`](https://github.com/MartinHjelmare/aiohomeconnect/commit/5ad11fe0d231be42fc8c37834f95e5f43706272f))


## v0.21.0 (2025-10-15)

### Features

- Add interior illuminance active status
  ([#106](https://github.com/MartinHjelmare/aiohomeconnect/pull/106),
  [`8be5262`](https://github.com/MartinHjelmare/aiohomeconnect/commit/8be526226303b81f6b571b568b036592c93429a9))


## v0.20.0 (2025-09-25)

### Features

- Add Spotless series related features
  ([#103](https://github.com/MartinHjelmare/aiohomeconnect/pull/103),
  [`c0b5a81`](https://github.com/MartinHjelmare/aiohomeconnect/commit/c0b5a8149a69c84680b03aaf50f009ab7405cee5))


## v0.19.0 (2025-08-25)

### Features

- Add features related to new appliances
  ([#95](https://github.com/MartinHjelmare/aiohomeconnect/pull/95),
  [`0b5cb1d`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0b5cb1db0eaddea16987a5c39356db55b7259272))


## v0.18.1 (2025-06-20)

### Bug Fixes

- Set higher timeout for requests ([#81](https://github.com/MartinHjelmare/aiohomeconnect/pull/81),
  [`4f4de10`](https://github.com/MartinHjelmare/aiohomeconnect/commit/4f4de10af427be83c469c903f2aba225f0cf27a7))


## v0.18.0 (2025-06-17)

### Features

- Add data to debug logs ([#80](https://github.com/MartinHjelmare/aiohomeconnect/pull/80),
  [`59efaaf`](https://github.com/MartinHjelmare/aiohomeconnect/commit/59efaafba659c951f6ffbc0df149ffa4c4ccd522))


## v0.17.1 (2025-05-29)

### Bug Fixes

- Handle no content on HTTP error ([#77](https://github.com/MartinHjelmare/aiohomeconnect/pull/77),
  [`9779ca6`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9779ca676d7ab63c2ee5881583e376ebebe80f5b))


## v0.17.0 (2025-04-04)

### Features

- Add logs for unknown keys in event, program, setting and status models
  ([#66](https://github.com/MartinHjelmare/aiohomeconnect/pull/66),
  [`2b5ead6`](https://github.com/MartinHjelmare/aiohomeconnect/commit/2b5ead6980e93a862bed23f3f2ae18f54f86f872))


## v0.16.3 (2025-03-07)

### Bug Fixes

- Set correct request accept header
  ([#64](https://github.com/MartinHjelmare/aiohomeconnect/pull/64),
  [`9ce3e7c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9ce3e7c7c14b1366fcd5709ad71132797158d3b3))


## v0.16.2 (2025-03-04)


## v0.16.1 (2025-03-04)


## v0.16.0 (2025-03-01)

### Features

- Improve exceptions and cli logging
  ([#61](https://github.com/MartinHjelmare/aiohomeconnect/pull/61),
  [`62b1bbc`](https://github.com/MartinHjelmare/aiohomeconnect/commit/62b1bbce54236fcba758bb0c3d8a9baec7b2c0e2))


## v0.15.1 (2025-02-27)

### Bug Fixes

- Missing error handling at get available commands endpoint
  ([#60](https://github.com/MartinHjelmare/aiohomeconnect/pull/60),
  [`2bf902b`](https://github.com/MartinHjelmare/aiohomeconnect/commit/2bf902b795e5987eed2b758e3ed363b3e0fbbd7f))


## v0.15.0 (2025-02-25)

### Features

- Add retry after info from rate limit error
  ([#58](https://github.com/MartinHjelmare/aiohomeconnect/pull/58),
  [`675aa3f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/675aa3f8b85feb0ea1975460b45d65f53f985962))


## v0.14.0 (2025-02-25)

### Features

- Add cavity temperature ([#59](https://github.com/MartinHjelmare/aiohomeconnect/pull/59),
  [`a160e37`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a160e37167038cb38b4174f210841f3ae0f9e622))


## v0.13.0 (2025-02-20)

### Build System

- Run copier update ([#54](https://github.com/MartinHjelmare/aiohomeconnect/pull/54),
  [`712d2b4`](https://github.com/MartinHjelmare/aiohomeconnect/commit/712d2b45765b6f91147164c8292b96a22b500a4d))

### Features

- Add set selected program option to cli
  ([#57](https://github.com/MartinHjelmare/aiohomeconnect/pull/57),
  [`29a68cf`](https://github.com/MartinHjelmare/aiohomeconnect/commit/29a68cf686de140bd34226191f8554ea1b162946))


## v0.12.3 (2025-02-01)

### Bug Fixes

- Make program model key optional ([#53](https://github.com/MartinHjelmare/aiohomeconnect/pull/53),
  [`9d354ec`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9d354ec82996fae80cec1d5d9d69b712b73af80d))


## v0.12.2 (2025-01-31)

### Bug Fixes

- Include debug log of request and response and sse event
  ([#52](https://github.com/MartinHjelmare/aiohomeconnect/pull/52),
  [`9e0a719`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9e0a71921b5aca2909ac406190117c0c7aa8640b))


## v0.12.1 (2025-01-29)

### Bug Fixes

- Use `raw_key` for the correct dataclasses for programs
  ([#51](https://github.com/MartinHjelmare/aiohomeconnect/pull/51),
  [`a489f6e`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a489f6eaaeeed7b0da8e9f6a8f5d676cbcb899d4))


## v0.12.0 (2025-01-29)

### Features

- Add `raw_key` field ([#50](https://github.com/MartinHjelmare/aiohomeconnect/pull/50),
  [`d7ed726`](https://github.com/MartinHjelmare/aiohomeconnect/commit/d7ed72636a2af53f3a7ced3f6f477e5e20d27ba0))


## v0.11.4 (2025-01-25)

### Bug Fixes

- Ignore `None` values at models used at `PUT` requests
  ([#48](https://github.com/MartinHjelmare/aiohomeconnect/pull/48),
  [`6d8000f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6d8000f99044a704274394cb097232943609d165))


## v0.11.3 (2025-01-24)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.115.7
  ([`9979e6d`](https://github.com/MartinHjelmare/aiohomeconnect/commit/9979e6dddcd49da9870e9a746d2a298d5bc36349))


## v0.11.2 (2025-01-17)

### Bug Fixes

- Fix requests that have a body ([#46](https://github.com/MartinHjelmare/aiohomeconnect/pull/46),
  [`13134f4`](https://github.com/MartinHjelmare/aiohomeconnect/commit/13134f4bb3d5e6409120958ef79d2e6e579af52d))


## v0.11.1 (2025-01-16)

### Bug Fixes

- Raise exception only on error request
  ([#45](https://github.com/MartinHjelmare/aiohomeconnect/pull/45),
  [`e5479a7`](https://github.com/MartinHjelmare/aiohomeconnect/commit/e5479a7577d208a0ed6863a083f6e689eb875b96))


## v0.11.0 (2025-01-14)

### Features

- **models**: Reference options, settings, and status enum keys at events enum
  ([#43](https://github.com/MartinHjelmare/aiohomeconnect/pull/43),
  [`e391340`](https://github.com/MartinHjelmare/aiohomeconnect/commit/e391340c3af2c3545f5d6f404784e9e0a3ba7d1a))


## v0.10.0 (2025-01-13)

### Features

- Raise exceptions on HTTP errors ([#44](https://github.com/MartinHjelmare/aiohomeconnect/pull/44),
  [`112cd75`](https://github.com/MartinHjelmare/aiohomeconnect/commit/112cd75094285117201d0672072ec61d0ffcd7a5))


## v0.9.0 (2025-01-10)

### Features

- Support unknown enum values ([#41](https://github.com/MartinHjelmare/aiohomeconnect/pull/41),
  [`efced94`](https://github.com/MartinHjelmare/aiohomeconnect/commit/efced94961f56e1f6621c587113f18d067231158))


## v0.8.0 (2025-01-09)

### Features

- **models**: Complete string enumerations and fix names
  ([#40](https://github.com/MartinHjelmare/aiohomeconnect/pull/40),
  [`b92e281`](https://github.com/MartinHjelmare/aiohomeconnect/commit/b92e2818623a4d72539eb362cbe5721d14d43e31))


## v0.7.5 (2025-01-06)

### Bug Fixes

- Set default values for optional model attributes
  ([#37](https://github.com/MartinHjelmare/aiohomeconnect/pull/37),
  [`bb2744a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/bb2744a165fbcab5e0de9a4c58e10e7d5f6a0a66))


## v0.7.4 (2025-01-06)

### Bug Fixes

- Home appliance model ([#36](https://github.com/MartinHjelmare/aiohomeconnect/pull/36),
  [`5cd6e06`](https://github.com/MartinHjelmare/aiohomeconnect/commit/5cd6e064673bff8df9c9fc5ec4f8259682d2b58e))


## v0.7.3 (2024-12-20)

### Bug Fixes

- **deps**: Update dependency authlib to v1.4.0
  ([`be1d018`](https://github.com/MartinHjelmare/aiohomeconnect/commit/be1d018b1b21d10ef91d438ec65663da7bad9447))


## v0.7.2 (2024-12-15)

### Bug Fixes

- **deps**: Update dependency uvicorn to ^0.34.0
  ([`a36533c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a36533c29baa1786c98e8d00cb145ad4be1c131f))


## v0.7.1 (2024-12-14)

### Bug Fixes

- **deps**: Update dependency uvicorn to ^0.33.0
  ([`0f91cc5`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0f91cc5f8c37027469fd7b0ded6e35489a825698))


## v0.7.0 (2024-12-12)

### Features

- Add SSE streams ([#34](https://github.com/MartinHjelmare/aiohomeconnect/pull/34),
  [`36a53a4`](https://github.com/MartinHjelmare/aiohomeconnect/commit/36a53a4eedac701b359857f1f75475fcec5547c3))


## v0.6.4 (2024-12-07)

### Bug Fixes

- **deps**: Update dependency httpx to v0.28.1
  ([`8939e1c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/8939e1c7324683a520c79b2f34227875825bd697))


## v0.6.3 (2024-12-04)

### Bug Fixes

- **deps**: Update dependency typer to v0.15.1
  ([`5fd604d`](https://github.com/MartinHjelmare/aiohomeconnect/commit/5fd604d740bea69d2c7166033795471ac6507b2d))


## v0.6.2 (2024-12-04)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.115.6
  ([`984e2eb`](https://github.com/MartinHjelmare/aiohomeconnect/commit/984e2ebc10baee0fef5189b9b5b8c9d7ff61eb8f))


## v0.6.1 (2024-12-03)

### Bug Fixes

- **deps**: Update dependency typer to ^0.15.0
  ([`ff03685`](https://github.com/MartinHjelmare/aiohomeconnect/commit/ff03685e24742ee80cfd085b761bd0d5102d2beb))


## v0.6.0 (2024-11-30)

### Features

- Add dishwasher keys ([#31](https://github.com/MartinHjelmare/aiohomeconnect/pull/31),
  [`496079f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/496079fa4cc6a5e7e6d207710cc24d9a94e6c960))


## v0.5.2 (2024-11-29)

### Bug Fixes

- **deps**: Update httpx
  ([`a3cc541`](https://github.com/MartinHjelmare/aiohomeconnect/commit/a3cc541b5e1bbfad93f72c7d1633d0d05c908c32))


## v0.5.1 (2024-11-29)

### Bug Fixes

- **deps**: Update dependency typer to ^0.14.0
  ([`f1fd272`](https://github.com/MartinHjelmare/aiohomeconnect/commit/f1fd272aceab684fd1bdee711077108cbcc0df3f))


## v0.5.0 (2024-11-25)

### Features

- Add coffee machine keys ([#26](https://github.com/MartinHjelmare/aiohomeconnect/pull/26),
  [`d002752`](https://github.com/MartinHjelmare/aiohomeconnect/commit/d00275212d5662f6f1b50c5e10ed370d2a90e8ea))


## v0.4.0 (2024-11-24)

### Features

- Finish event keys ([#25](https://github.com/MartinHjelmare/aiohomeconnect/pull/25),
  [`3b2d74c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/3b2d74cc32571d8462be7a14e2eda65bc7f0f256))


## v0.3.0 (2024-11-24)

### Features

- Add model foundation ([#24](https://github.com/MartinHjelmare/aiohomeconnect/pull/24),
  [`722f614`](https://github.com/MartinHjelmare/aiohomeconnect/commit/722f61472d375debaf73c5fb40937e1495929fac))


## v0.2.13 (2024-11-23)

### Bug Fixes

- **deps**: Update dependency mashumaro to v3.15
  ([`6720330`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6720330a0127ae4315e697c3a0354246c1e31bea))


## v0.2.12 (2024-11-21)

### Bug Fixes

- **deps**: Update dependency uvicorn to v0.32.1
  ([`d9b8b88`](https://github.com/MartinHjelmare/aiohomeconnect/commit/d9b8b881ad309d7a5f622d5741fab340930d11a4))


## v0.2.11 (2024-11-19)

### Bug Fixes

- **deps**: Update dependency typer to v0.13.1
  ([`1c96fba`](https://github.com/MartinHjelmare/aiohomeconnect/commit/1c96fbad25a86f3381d00a619ddb655a31d72ed1))


## v0.2.10 (2024-11-12)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.115.5
  ([`c07099b`](https://github.com/MartinHjelmare/aiohomeconnect/commit/c07099b8797116ec6987fe1e5d97c8114018c7ba))


## v0.2.9 (2024-11-08)

### Bug Fixes

- **deps**: Update dependency typer to ^0.13.0
  ([`b450fda`](https://github.com/MartinHjelmare/aiohomeconnect/commit/b450fda42a96b21c39b31e45798e04f822686d12))


## v0.2.8 (2024-11-01)

### Bug Fixes

- **deps**: Update dependency rich to v13.9.4
  ([`60bc03b`](https://github.com/MartinHjelmare/aiohomeconnect/commit/60bc03b271a53df28fd37145f64846ea3d97640b))


## v0.2.7 (2024-10-28)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.115.4
  ([`6e546d9`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6e546d9be4aa24c51d01194452f1121ed7f414a3))


## v0.2.6 (2024-10-24)

### Bug Fixes

- **deps**: Update dependency mashumaro to v3.14
  ([`0ee6d7f`](https://github.com/MartinHjelmare/aiohomeconnect/commit/0ee6d7fe3e25ce6896b0783d03ef780aa82a555e))


## v0.2.5 (2024-10-22)

### Bug Fixes

- **deps**: Update dependency rich to v13.9.3
  ([`8bb77ee`](https://github.com/MartinHjelmare/aiohomeconnect/commit/8bb77ee3893eb6f1c7d246fbda161ac032dae762))


## v0.2.4 (2024-10-22)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.115.3
  ([`f6a6283`](https://github.com/MartinHjelmare/aiohomeconnect/commit/f6a6283b22582e2e0e4556f032415b132f2a1794))


## v0.2.3 (2024-10-15)

### Bug Fixes

- **deps**: Update dependency uvicorn to ^0.32.0
  ([`49d3f81`](https://github.com/MartinHjelmare/aiohomeconnect/commit/49d3f81b3e0e488105f7a7f5b8af9307b04311bf))


## v0.2.2 (2024-10-12)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.115.2
  ([`ccb61a0`](https://github.com/MartinHjelmare/aiohomeconnect/commit/ccb61a0a0a2afbcf27d75bb0ba8f6d7ef4f743c5))


## v0.2.1 (2024-10-10)

### Bug Fixes

- **deps**: Update dependency uvicorn to v0.31.1
  ([`285c771`](https://github.com/MartinHjelmare/aiohomeconnect/commit/285c771dbc0c76f47a01dfd05c64b435a293ef1c))


## v0.2.0 (2024-10-07)

### Features

- Add swagger parser ([#12](https://github.com/MartinHjelmare/aiohomeconnect/pull/12),
  [`aefbefa`](https://github.com/MartinHjelmare/aiohomeconnect/commit/aefbefa9378c7a505e1fca93c28dce69a3a9a46f))


## v0.1.9 (2024-10-04)

### Bug Fixes

- **deps**: Update dependency rich to v13.9.2
  ([`7513478`](https://github.com/MartinHjelmare/aiohomeconnect/commit/751347844d7e32996b6b8ffb7651502fd28f1144))


## v0.1.8 (2024-10-01)

### Bug Fixes

- **deps**: Update dependency rich to v13.9.1
  ([`7737f85`](https://github.com/MartinHjelmare/aiohomeconnect/commit/7737f85453212005bb9c55bffdd5a7d131763a7c))


## v0.1.7 (2024-09-28)

### Bug Fixes

- **deps**: Update dependency uvicorn to ^0.31.0
  ([`d42aafd`](https://github.com/MartinHjelmare/aiohomeconnect/commit/d42aafdbee1c96658f520cec0a05a2a013750ce7))


## v0.1.6 (2024-09-18)

### Bug Fixes

- **deps**: Update dependency fastapi to ^0.115.0
  ([`ddfa69a`](https://github.com/MartinHjelmare/aiohomeconnect/commit/ddfa69a4a03ad2639815dc341637d88cea82d44a))


## v0.1.5 (2024-09-14)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.114.2
  ([`d6696fc`](https://github.com/MartinHjelmare/aiohomeconnect/commit/d6696fc00c89a6948349f4102e5066242be8b3ab))


## v0.1.4 (2024-09-11)

### Bug Fixes

- **deps**: Update dependency fastapi to v0.114.1
  ([`aef28b9`](https://github.com/MartinHjelmare/aiohomeconnect/commit/aef28b92e7ab2db460f9e181cee441c139429112))


## v0.1.3 (2024-09-10)

### Bug Fixes

- **deps**: Update dependency rich to v13.8.1
  ([`6a8e428`](https://github.com/MartinHjelmare/aiohomeconnect/commit/6a8e4288887871d8c7ad844b08f5fc13d273b079))


## v0.1.2 (2024-09-07)

### Bug Fixes

- **deps**: Update dependency fastapi to ^0.114.0
  ([`867393c`](https://github.com/MartinHjelmare/aiohomeconnect/commit/867393c0f36fcc581e487616f1d510118ff415a7))


## v0.1.1 (2024-08-29)

### Bug Fixes

- **deps**: Update dependency typer to ^0.12.0
  ([`b3f841d`](https://github.com/MartinHjelmare/aiohomeconnect/commit/b3f841dabb1e6072d120b78219d16e8f8ae7a827))


## v0.1.0 (2024-08-28)

### Features

- Add base client ([#2](https://github.com/MartinHjelmare/aiohomeconnect/pull/2),
  [`9578126`](https://github.com/MartinHjelmare/aiohomeconnect/commit/95781265581a8231b39c76ba9c58f7df606702d5))


## v0.0.0 (2024-01-01)

- Initial Release
