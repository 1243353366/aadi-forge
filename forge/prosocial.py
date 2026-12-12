"""8. Prosocial single-file family: clearly-named own-machine templates.
Backdoor-shaped capability warning, consent prompt, delete-to-uninstall.
Refuses public scope. No daemon/persistence/remote/command execution."""
import ipaddress
WARNING=("WARNING: this tool shape resembles a backdoor. It is optional, "
 "operator-controlled, runs in the foreground on YOUR machine only, "
 "author has no access. Delete the file to uninstall completely.")
def check_scope(cidr,operator_confirmed_authorized=False):
    """Scope shape check only. It cannot prove ownership/authorization;
    operator must explicitly confirm the LAN is theirs/authorized."""
    if not operator_confirmed_authorized:
        raise ValueError("operator must confirm own/authorized LAN; check cannot prove it")
    if "%" in str(cidr): raise ValueError("zone identifiers refused")
    net=ipaddress.ip_network(cidr,strict=True)  # host bits set = refused, no widening
    nets=[ipaddress.ip_network(n) for n in
      ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16","127.0.0.0/8",
       "169.254.0.0/16","::1/128","fc00::/7","fe80::/10")]
    if not any(net.version==n.version and net.subnet_of(n) for n in nets):
        raise ValueError("public/special scope refused: own machine / authorized LAN only")
    if net.num_addresses>256: raise ValueError("scope capped at 256 addresses")
    return str(net)
def template(name):
    if name not in {"local_inventory","canary_listener","topology_report"}:
        raise ValueError("unknown template")
    return {"name":name,"single_file":True,"warning":WARNING,
      "consent":"operator must type yes before LAN/canary action; decline/EOF aborts",
      "network_default":"none","persistence":False,"remote_access":False,
      "author_access":False,"uninstall":"delete the file","verdict":None}
