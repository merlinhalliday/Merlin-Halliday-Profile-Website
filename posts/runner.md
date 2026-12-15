title: My monitoring service is active. Is it collecting anything?
category: GitHub Actions · Linux
order: 2
cover: runner
alt: Python from the WebSocket driver updating its clock before checking for PONG.
summary: A flat line on a graph could mean the price hasn’t moved. It could also mean I’ve spent twenty minutes faithfully recording my last observation.

Suppose I’ve been monitoring a price on Polymarket and the line on my graph has been perfectly flat for twenty minutes. How would I establish whether I’d just observed twenty minutes of absolutely nothing happening?

I rather like this problem. My background is in research, and I’m very aware of how easy it is to spend ages thinking about what an observation means before checking whether you actually made one.

In this case I can get three encouraging answers from the infrastructure and still be none the wiser about the price.

## 1. GitHub says the deployment succeeded

I set up a self-hosted GitHub Actions runner on a Linux VM in Google Cloud. A push to `main` in my private repository starts the job. The runner checks out the revision and uses rsync to copy it into the live application directory.

Two exclusions in that command explain quite a lot about the design.

```bash
rsync -av --delete \
  --exclude '.git' \
  --exclude 'venv' \
  ./ "$app_directory/"
```

I want an obsolete Python module to disappear from the server when I remove it from Git. I also want the virtual environment to survive the sync.

There’s an asymmetry there. If I delete an importable file from my source tree, rsync can remove it. If I delete a package from my requirements file, installing the remaining requirements into an existing environment can leave the old package available. I could accidentally keep importing it for months and only discover the problem on a clean machine.

That’s one reason the [Jenkins job for this website](/projects/jenkins) creates a fresh environment for each release.

## 2. Linux says the service is active

After installing the dependencies, the workflow restarts the service and calls `systemctl is-active`. It allows fifteen attempts, twenty seconds apart. If they all fail, it prints the service status and the last hundred journal entries before failing the job.

Fifteen lots of twenty seconds sounds like five minutes of monitoring. Here’s the bit that determines how much evidence I actually have.

```bash
if [ "$state" = "active" ]; then
    exit 0
fi
sleep 20
```

The first successful poll ends the job. A process that starts promptly and falls over ten seconds later can have a very successful deployment indeed.

## 3. The socket has heard from the server

In my WebSocket driver I keep track of when I last heard anything using Python’s monotonic clock. Here’s the order of operations just after a receive.

```python
self.last_message_monotonic = time.monotonic()
if isinstance(raw, str):
    raw_text = raw.strip().upper()
    if raw_text == "PONG":
        continue
```

I update the clock **before** I check what arrived. During a quiet spell the driver sends a heartbeat. A reply resets that clock and goes no further. Even a genuine market update could be for a different asset on the same connection.

That’s entirely reasonable behaviour for a connection timer. I’d get into trouble if I labelled it “last price received” on a dashboard.

## What I’d put under the graph

My market state already holds a snapshot per asset, including the best bid, best ask and an event timestamp when one is supplied. I’d add a local receipt time for each usable observation and keep the last change in value separately.

Then I could distinguish “received the same quote again” from “received a heartbeat”. If the feed only sends changes, I’d need a fresh snapshot or another independent check before claiming the quote was unchanged during a quiet period.

Until then I’d leave a gap in the graph. It’s amazing how much confidence you can convey with a straight line between two points.
