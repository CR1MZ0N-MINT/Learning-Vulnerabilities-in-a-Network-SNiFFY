import argparse
import sys
import socket
from colorama import init, Fore
from threading import Thread, Lock
from queue import Queue

# Initialize colorama
init()
GREEN = Fore.GREEN
RESET = Fore.RESET
GRAY = Fore.LIGHTBLACK_EX

# ASCII Banner
print(Fore.GREEN + '''
______________________________________________
----------------------------------------------
            
██████╗  █████╗ ███╗   ██╗██████╗ ██╗████████╗
██╔══██╗██╔══██╗████╗  ██║██╔══██╗██║╚══██╔══╝
██████╔╝███████║██╔██╗ ██║██║  ██║██║   ██║   
██╔══██╗██╔══██║██║╚██╗██║██║  ██║██║   ██║   
██████╔╝██║  ██║██║ ╚████║██████╔╝██║   ██║   
╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ╚═╝   ╚═╝
______________________________________________      
----------------------------------------------
''' + Fore.RESET)

# Number of threads
N_THREADS = 200
q = Queue()
print_lock = Lock()

def port_scan(host, port):
    """
    Scan a single port on the given host.
    """
    try:
        port = int(port)
        s = socket.socket()
        s.settimeout(1)
        s.connect((host, port))
    except (ConnectionRefusedError, socket.timeout, OSError):
        with print_lock:
            print(f"{GRAY}{host:15}:{port:5} is closed  {RESET}", end='\r')
    else:
        with print_lock:
            print(f"{GREEN}{host:15}:{port:5} is open    {RESET}")
    finally:
        s.close()

def scan_thread(host):
    """
    Worker function to scan ports from the queue.
    """
    while True:
        port = q.get()
        port_scan(host, port)
        q.task_done()

def main(host, ports):
    """
    Start threads and begin scanning.
    """
    for _ in range(N_THREADS):
        t = Thread(target=scan_thread, args=(host,))
        t.daemon = True
        t.start()

    for port in ports:
        q.put(port)

    q.join()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simple port scanner")
    parser.add_argument("host", help="Host to scan.")
    parser.add_argument("--ports", "-p", dest="port_range", default="1-65535",
                        help="Port range to scan, format: start-end (default: 1-65535)")
    args = parser.parse_args()

    host = args.host
    port_range = args.port_range

    # Validate and parse port range
    try:
        if "-" not in port_range:
            raise ValueError("Invalid port range format. Use start-end (e.g., 20-80).")

        start_port, end_port = map(int, port_range.split("-"))
        if not (1 <= start_port <= 65535 and 1 <= end_port <= 65535 and start_port <= end_port):
            raise ValueError("Invalid port numbers. Ports must be between 1 and 65535.")
    except ValueError as e:
        print(f"{Fore.RED}Error: {e}{RESET}")
        sys.exit(1)

    ports = list(range(start_port, end_port + 1))
    main(host, ports)
