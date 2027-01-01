(usage)=

# Usage

This page assumes that you completed the {ref}`installation steps <installation>`. It shows the common tasks. The {py:mod}`API reference <aiohomeconnect.client>` lists all methods.

The [Home Connect API documentation](https://api-docs.home-connect.com/) describes the appliances, their programs, options, settings and events, and the rate limits.

## Authentication

The Home Connect API uses OAuth 2.0. The client in this library does not get or refresh tokens. The [authorization page](https://api-docs.home-connect.com/authorization) of the API documentation tells you how to do this. The module `aiohomeconnect.const` has the URLs that you need: `OAUTH2_AUTHORIZE` and `OAUTH2_TOKEN`.

To give the access token to the library, write a subclass of {py:class}`~aiohomeconnect.client.AbstractAuth`:

```python
from httpx2 import AsyncClient

from aiohomeconnect.client import AbstractAuth


class Auth(AbstractAuth):
    """Give the access token to the library."""

    def __init__(self, httpx_client: AsyncClient, host: str, access_token: str) -> None:
        super().__init__(httpx_client, host)
        self._access_token = access_token

    async def async_get_access_token(self) -> str:
        """Return a valid access token."""
        return self._access_token
```

The library calls `async_get_access_token` before each request. An access token has a limited lifetime, so a real application must refresh an expired token in this method. The library does not change the exceptions that this method raises.

## Create a client

{py:class}`~aiohomeconnect.client.Client` has the methods that call the API. This example uses the class `Auth` from the previous example and prints the appliances of the user account:

```python
from httpx2 import AsyncClient

from aiohomeconnect.client import Client
from aiohomeconnect.const import API_ENDPOINT


async def main(access_token: str) -> None:
    async with AsyncClient() as httpx_client:
        client = Client(Auth(httpx_client, API_ENDPOINT, access_token))

        appliances = await client.get_home_appliances()
        for appliance in appliances.homeappliances:
            print(appliance.ha_id, appliance.name, appliance.type, appliance.connected)
```

Use `asyncio.run(main(access_token))` to run the example.

The library needs an `AsyncClient` of [`httpx2`](https://pydantic.dev/docs/httpx2/). An `AsyncClient` of `httpx` does not work.

The library does not close the `AsyncClient`. Your application must close it. In this example, `async with` does this.

For an account in China, use `API_ENDPOINT_CHINA`, `OAUTH2_AUTHORIZE_CHINA` and `OAUTH2_TOKEN_CHINA`.

Most of the other methods need the `ha_id` of an appliance. The examples that follow are functions that get the client and, if necessary, the `ha_id`.

## Status and settings

A status is read-only. You can change a setting:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model import SettingKey


async def show_state(client: Client, ha_id: str) -> None:
    status = await client.get_status(ha_id)
    for item in status.status:
        print(item.key, item.value, item.unit)

    settings = await client.get_settings(ha_id)
    for setting in settings.settings:
        print(setting.key, setting.value)


async def turn_on(client: Client, ha_id: str) -> None:
    await client.set_setting(
        ha_id,
        setting_key=SettingKey.BSH_COMMON_POWER_STATE,
        value="BSH.Common.EnumType.PowerState.On",
    )
```

The API has a limit for the number of requests for each day. Read the state one time, and then use the {ref}`events <usage-events>` to keep it up to date.

## Programs

Get the programs that are available now, and the options of one program with their constraints:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model import ProgramKey


async def show_programs(client: Client, ha_id: str) -> None:
    available = await client.get_available_programs(ha_id)
    for program in available.programs:
        print(program.key, program.name)

    definition = await client.get_available_program(
        ha_id, program_key=ProgramKey.DISHCARE_DISHWASHER_ECO_50
    )
    for option in definition.options or []:
        print(option.key, option.type, option.unit, option.constraints)
```

The options depend on the appliance and the program. Examine the available program before you set an option. Many appliances update the options when you select a program. For the correct options and constraints, first select the program with `set_selected_program`, without options. Then get the available program.

Start a program with options, and stop it. The value of `BSH_COMMON_START_IN_RELATIVE` is in seconds. You can set this option when you start a program, but not when you select it:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model import Option, OptionKey, ProgramKey


async def start_dishwasher(client: Client, ha_id: str) -> None:
    await client.start_program(
        ha_id,
        program_key=ProgramKey.DISHCARE_DISHWASHER_ECO_50,
        options=[
            Option(key=OptionKey.BSH_COMMON_START_IN_RELATIVE, value=1800),
            Option(key=OptionKey.DISHCARE_DISHWASHER_SILENCE_ON_DEMAND, value=True),
        ],
    )


async def stop_dishwasher(client: Client, ha_id: str) -> None:
    await client.stop_program(ha_id)
```

The API accepts a start only if remote control and remote start are active on the appliance. The API documentation has the [full list of conditions](https://api-docs.home-connect.com/general#start-program).

There are more methods for the selected program, the active program and their options, for example `set_selected_program` and `set_active_program_option`.

## Commands

A command does one action on the appliance:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model import CommandKey


async def pause(client: Client, ha_id: str) -> None:
    await client.put_command(
        ha_id, command_key=CommandKey.BSH_COMMON_PAUSE_PROGRAM, value=True
    )
```

`get_available_commands` returns the commands that are available now.

## Language

Fields such as `name` and `display_value` are text for the user. Most methods have the parameter `accept_language`, which sets the language of this text. The default is `Language.EN`. The enum `Language` has the languages that the library supports:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model import Language


async def show_german_names(client: Client, ha_id: str) -> None:
    settings = await client.get_settings(ha_id, accept_language=Language.DE)
    for setting in settings.settings:
        print(setting.name)
```

## Unknown keys

The keys of programs, options, settings, status items and events are enums. If the API sends a key that the library does not know, `key` is `UNKNOWN` and `raw_key` holds the key that the API sent:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model import StatusKey


async def show_unknown_status(client: Client, ha_id: str) -> None:
    status = await client.get_status(ha_id)
    for item in status.status:
        if item.key is StatusKey.UNKNOWN:
            print(item.raw_key, item.value)
```

Command keys are different. They have no `UNKNOWN`, and `get_available_commands` raises `HomeConnectResponseError` if the API sends a command that the library does not know.

## Errors

All errors of the library are subclasses of {py:class}`~aiohomeconnect.model.error.HomeConnectError`:

| Error | Cause |
| --- | --- |
| {py:class}`~aiohomeconnect.model.error.HomeConnectApiError` | The API sent an error response. The error has the attributes `key`, `description` and `status_code`. |
| {py:class}`~aiohomeconnect.model.error.HomeConnectRequestError` | The request or the event stream failed, for example because of a network problem. |
| {py:class}`~aiohomeconnect.model.error.HomeConnectResponseError` | The library cannot parse the data of a successful response or of an event. |
| {py:class}`~aiohomeconnect.model.error.EventStreamInterruptedError` | The server closed the event stream unexpectedly, or there was no data for 60 seconds. |

If an open event stream breaks, the library can raise `EventStreamInterruptedError` or `HomeConnectRequestError`. Handle both.

`HomeConnectApiError` has subclasses for specific cases, for example `UnauthorizedError`, `NoProgramActiveError` and `TooManyRequestsError`. The module {py:mod}`aiohomeconnect.model.error` has all of them.

`TooManyRequestsError` has the attribute `retry_after`. It is the number of seconds to wait before the next request, or `None` if the API did not send a valid value:

```python
from aiohomeconnect.client import Client
from aiohomeconnect.model.error import HomeConnectError, TooManyRequestsError


async def try_stop(client: Client, ha_id: str) -> None:
    try:
        await client.stop_program(ha_id)
    except TooManyRequestsError as err:
        if err.retry_after is None:
            print("Too many requests")
        else:
            print(f"Too many requests, wait {err.retry_after} seconds")
    except HomeConnectError as err:
        print(f"Cannot stop the program: {err}")
```

(usage-events)=

## Events

`stream_all_events` gives the events of all appliances. `stream_events` gives the events of one appliance. Both return an asynchronous generator, and the connection to the API stays open while you use the generator:

```python
from contextlib import aclosing

from aiohomeconnect.client import Client
from aiohomeconnect.model import EventKey

PRESENT = "BSH.Common.EnumType.EventPresentState.Present"


async def wait_for_program_finished(client: Client) -> bool:
    async with aclosing(client.stream_all_events()) as events:
        async for message in events:
            if message is None:
                print("Connected")
                continue
            for event in message.data.items:
                print(message.ha_id, message.type, event.key, event.value)
                if (
                    event.key is EventKey.BSH_COMMON_EVENT_PROGRAM_FINISHED
                    and event.value == PRESENT
                ):
                    return True
    return False
```

The function returns `False` if the server closes the stream before a program is finished.

- The first item is `None`. It tells you that the connection is open.
- Each item after that is an {py:class}`~aiohomeconnect.model.event.EventMessage` with the `ha_id` of the appliance, the `type` ({py:class}`~aiohomeconnect.model.event.EventType`) and the events in `data.items`. The list is empty if the message has no data.
- The library does not give you the `KEEP-ALIVE` messages, or messages of a type that it does not know.

### Close the event stream

Always use [`contextlib.aclosing`](https://docs.python.org/3/library/contextlib.html#contextlib.aclosing), as in the example. If you leave the `async for` loop early, with `break`, `return` or an exception, Python does not close the generator. The connection then stays open until Python removes the generator from memory.

This is important because the API permits only a small number of open event streams for each client and user account. With `aclosing`, the generator closes when the block ends, and the library closes the connection before the program continues after the block.

### Connect again

The library does not connect again when the stream stops. The stream can stop in these ways:

- The connection fails. The library raises `EventStreamInterruptedError` or `HomeConnectRequestError`.
- An event is larger than 1 MiB, the limit of `httpx2`. The library raises `HomeConnectRequestError`.
- The API refuses the connection. The library raises `HomeConnectApiError` or one of its subclasses.
- The data of an event is not correct. The library raises `HomeConnectResponseError`.
- The server closes the stream correctly. The loop ends with no error.

An application that must continue to get events needs its own loop. This example waits longer after each failure until it gets a message again, because the API limits the number of requests and errors. It stops if the API does not accept the access token:

```python
import asyncio
from contextlib import aclosing

from aiohomeconnect.client import Client
from aiohomeconnect.model.error import (
    HomeConnectError,
    TooManyRequestsError,
    UnauthorizedError,
)

MIN_DELAY = 10
MAX_DELAY = 600


async def listen(client: Client) -> None:
    delay = MIN_DELAY
    while True:
        try:
            async with aclosing(client.stream_all_events()) as events:
                async for message in events:
                    if message is None:
                        # Connected: read the current state here.
                        continue
                    delay = MIN_DELAY
                    print(message)
        except UnauthorizedError:
            raise
        except TooManyRequestsError as err:
            delay = max(delay, err.retry_after or 0)
            print(f"Too many requests, wait {delay} seconds")
        except HomeConnectError as err:
            print(f"The event stream stopped: {err}")
        await asyncio.sleep(delay)
        delay = min(delay * 2, MAX_DELAY)
```

An exception from your `async_get_access_token` can also stop this loop. The loop continues only for a `HomeConnectError` that is not an `UnauthorizedError`. For a temporary problem during a token refresh, raise `HomeConnectRequestError` in this method, and the loop tries again.

The library does not ask for the events that occurred while the stream was closed. Read the state again after each new connection. Read only the appliances that are connected, and handle the errors of each appliance separately. If not, an error for one appliance stops the event stream for all appliances.

## Command line

The package has a command line tool to try the API. The extra `cli` installs the dependencies of the tool:

```bash
pip install "aiohomeconnect[cli]"
aiohomeconnect --help
```

The commands need the client ID and the client secret of your Home Connect application. Run the command `authorize` first.
