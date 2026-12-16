# statelyai-xstate is deprecated

Use [xstate](https://pypi.org/project/xstate/) for new installations and updates. This is the last release under the `statelyai-xstate` name. Your Python imports stay the same.

## New installations

Use Python 3.11 or later. Run `python -m pip install xstate` or `uv add xstate`.

## Migrate from statelyai-xstate

Both packages install files under `xstate`. Remove the old distribution first, then reinstall `xstate` to restore any shared files. Replace `statelyai-xstate` in your requirements files and keep any extras, such as `xstate[validation]`.

### pip

```sh
python -m pip uninstall statelyai-xstate
python -m pip install --upgrade --force-reinstall xstate
python -m xstate.checkout
```

### uv

```sh
uv remove statelyai-xstate
uv add xstate --reinstall-package xstate
uv run python -m xstate.checkout
```

If the dependency belongs to a group or extra, pass the same `--group NAME` or `--optional NAME` to both uv commands that change dependencies.

The checkout example prints `Charge 3`. See the [XState for Python documentation](https://github.com/statelyai/xstate-python#readme) for examples and compatibility details.

## Verify your imports

```python
from xstate import Actor
from xstate.checkout import Purchase, machine

with Actor(machine) as actor:
    actor.send(Purchase(price=3))
    assert actor.snapshot.context.balance == 7
```
