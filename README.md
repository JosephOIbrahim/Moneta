<p>
  <img src="assets/readme/wordmark.png" alt="MONETA" width="420">
</p>

# Long-term memory for AI agents.

Moneta keeps the memories that prove useful and lets the rest fade.

<br>

<a href="#01-install"><img src="assets/readme/install-moneta.svg" alt="Install Moneta" height="64"></a>

<sub>v1.3.1 · Needs Python 3.11 or newer. Tested on Python 3.14.2 on Windows and 3.13 on Linux.</sub>

<br>

> [!WARNING]
> **A power cut can lose recent memories** on Windows and macOS, even after a save. Keep a backup of anything you can't lose. [The details](#04-limits)

<br>

| Go to | When you want to |
|:---|:---|
| **[01 Install](#01-install)** | Get v1.3.1 running |
| **[02 Use](#02-use)** | Save and find a memory |
| **[03 Houdini](#03-houdini)** | Use it inside Houdini |
| **[04 Limits](#04-limits)** | Know what can go wrong |
| **[05 Reference](#05-reference)** | Read the API, the evidence and the license |

<img src="assets/readme/section-1.svg" alt="Section 1 of 5" width="100%" height="80">

## 01 Install

**The branch matters.** `main` still holds the older v1.2 code. The `checkout` line below gets you v1.3.1.

```bash
git clone https://github.com/JosephOIbrahim/Moneta.git
cd Moneta
git checkout --detach v1.3.1
python -m pip install -e ".[dev]"
```

<br>

**Check that it works**

```bash
python -c "import moneta; moneta.smoke_check(); print('OK')"
```

You should see `OK`. This tests memory in RAM only, not Houdini or recovery.

<br>

If `python` isn't found, try `python3`.

<img src="assets/readme/section-2.svg" alt="Section 2 of 5" width="100%" height="80">

## 02 Use

```python
import moneta

with moneta.Moneta(moneta.MonetaConfig.ephemeral(native="off")) as memory:
    vector = [1.0, 0.0, 0.0]  # Replace with your embedder's output.
    eid = memory.deposit("The user prefers concise answers.", vector)
    hits = memory.query(vector, limit=5)
    memory.signal_attention({eid: 0.3})

    # Your app decides when to run this.
    memory.run_sleep_pass()
```

This example keeps nothing on disk. **Your app supplies the embeddings.** Moneta never calls an AI model.

<br>

```mermaid
flowchart TD
    accTitle: The life of a memory
    accDescr: Your app deposits a memory. Moneta finds it when it is relevant. Your app signals that it helped. A sleep pass keeps what is useful and fades the rest.
    A["Your app<br/>saves a memory"] --> B["Moneta<br/>finds it later"]
    B --> C["Your app says<br/>it helped"]
    C --> D["Sleep pass keeps<br/>or fades it"]
    classDef default fill:#CFCFCF,stroke:#0A0A0A,stroke-width:1.5px,color:#0A0A0A
    classDef software fill:#FF7759,stroke:#0A0A0A,stroke-width:2.5px,color:#0A0A0A
    class B,D software
    linkStyle default stroke:#808080,stroke-width:2px
```

<sub>Orange is Moneta. Gray is your app.</sub>

<br>

| Call | What it does |
|:---|:---|
| **`deposit`** | Saves a memory with its embedding |
| **`query`** | Finds memories by relevance and usefulness |
| **`signal_attention`** | Marks a memory that helped |
| **`get_consolidation_manifest`** | Shows which memories are ready to be filed |
| **`run_sleep_pass`** | Fades, prunes and files. Your app runs it, not the agent |

<br>

To keep memories on disk or write them to USD, follow the **[v1.3.1 API reference](https://github.com/JosephOIbrahim/Moneta/blob/v1.3.1/docs/api.md)**.

<img src="assets/readme/section-3.svg" alt="Section 3 of 5" width="100%" height="80">

## 03 Houdini

v1.3.0 passed its checks on **Houdini 22.0.400**, run without the interface. v1.3.1 has not been run there yet. A live session hasn't been tested.

<br>

**Don't edit or reload `.moneta/usd` layers from a LOP network while a session is running.** Moneta logs shared layers it finds at startup, but it doesn't block them.

<br>

If you use [Synapse](https://github.com/JosephOIbrahim/Synapse), it installs its own copy, v1.3.0. You don't need this one as well.

**[Read the operator rules](https://github.com/JosephOIbrahim/Moneta/blob/v1.3.1/docs/OPERATOR_CARD_native.md)**

<img src="assets/readme/section-4.svg" alt="Section 4 of 5" width="100%" height="80">

## 04 Limits

| Limit | What it means for you |
|:---|:---|
| **Power loss** | Windows can roll back a save. macOS can lose one still in the drive's cache |
| **Closing isn't saving** | With a store on disk, run a sleep pass at least every 30 seconds. If it saves, a crash loses about that much |
| **One process per store** | Never let two apps use the same memory folder. Moneta doesn't stop them, and one can overwrite the other |
| **A failed USD save** | That batch can get stuck. Check the manifest |
| **Going back to rc1** | Follow the rollback steps first, or recent signals can be lost |

<br>

**[Read every limit and the rollback steps](https://github.com/JosephOIbrahim/Moneta/blob/v1.3.1/RELEASE_NOTES.md#honest-limits)**

**[Report a problem](https://github.com/JosephOIbrahim/Moneta/issues)**

<img src="assets/readme/section-5.svg" alt="Section 5 of 5" width="100%" height="80">

## 05 Reference

| Page | What it holds |
|:---|:---|
| **[Full guide](docs/guide.md)** | Test results, architecture and durability in detail |
| **[Release notes](https://github.com/JosephOIbrahim/Moneta/blob/v1.3.1/RELEASE_NOTES.md)** | What changed and what is still open |
| **[Decay tuning](https://github.com/JosephOIbrahim/Moneta/blob/v1.3.1/docs/decay-tuning.md)** | How fast memories fade |
| **[Synapse integration](docs/synapse-loop.md)** | How Synapse uses Moneta |
| **[Older main README](README-main-history.md)** | The v1.2 code and its history |

<br>

### License

**[Apache 2.0](LICENSE).** Patent applications are pending on parts of this work. Section 3 of the license is the patent license you get with this code, on the terms written there.

This covers the code on `main`. The files inside releases up to v1.3.1 still say "Proprietary". See also the [notice](NOTICE).
