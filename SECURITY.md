# Security

This pack is read-only guidance plus small scripts. `pq-check.sh` opens TLS connections to the hosts you name and sends no data and no login. Nothing in the repo stores or needs a secret.

## Reporting

If you find a way a script or skill here could leak data, run something you did not ask for, or mislead someone into a weaker setup, please report it privately: open the **Security** tab of this repository and choose **Report a vulnerability**. Please do not open a public issue for it.

I'm one person directing AI builders, so I will answer as soon as I can and will say plainly what I fixed and what I did not.

## Not a vulnerability

- A host's key exchange changing over time. The facts in this pack are dated snapshots; tell me by an ordinary issue and I'll update them.
- "Quantum hygiene" is this pack's name, not a promise that anything is quantum-safe.
