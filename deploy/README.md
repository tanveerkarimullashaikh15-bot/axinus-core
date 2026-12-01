# 24/7 AXINUS on a free Linux VM (Oracle Cloud Always Free)
1. Create the VM (Ubuntu 22.04/24.04, Ampere A1 2 OCPU/12 GB if available, else AMD micro). Add your SSH key.
2. SSH in, then: `git clone https://github.com/tanveerkarimullashaikh15-bot/axinus-core && cd axinus-core && bash deploy/setup.sh`
3. `nano ~/.axinus.env` -> paste your keys (same names as Colab Secrets) and your AXINUS_CODE.
4. Optional: copy your old Drive folder `AXINUS_SYSTEM` to `~/axinus_data/AXINUS_SYSTEM` (memory, notes, PDFs).
5. `sudo systemctl restart axinus` then `journalctl -u axinus -f` (look for `AXINUS boot done`).
6. Stop the Colab cell. Open the app: it finds the new URL by itself.
Update later: `cd axinus-core && git pull && sudo systemctl restart axinus`.
