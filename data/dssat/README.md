# DSSAT optional adapter boundary

DSSAT execution is out-of-process and optional. No DSSAT binary or licensed install
is included. The adapter currently generates input files/parses summary output and
has no verified launch/output contract. `docker compose --profile dssat run --rm
dssat_smoke` checks whether a user supplied binary is mounted at `/opt/dssat/dscsm048`;
exit 77 means NOT RUN/unavailable. A found binary is only an availability smoke test,
not a validated crop simulation. No engine auto-switch is permitted.
