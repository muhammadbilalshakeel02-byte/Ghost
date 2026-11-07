import argparse
import subprocess
import time
import threading
import os

# --- Configuration ---
# Replace this with your actual Cloudflare Tunnel credentials/configuration
TUNNEL_NAME = "my-ghost-tunnel" 
# Define the local port where the service (the "Ghost" service) is running
LOCAL_SERVICE_PORT = 8000 

def start_cloudflared_tunnel():
    """
    Starts the cloudflared tunnel service in the background.
    This assumes you have already authenticated/configured your tunnel.
    """
    print(f"Attempting to start Cloudflare Tunnel for service on port {LOCAL_SERVICE_PORT}...")

    # The command structure heavily depends on how you configured Cloudflare.
    # This is a common example using 'cloudflared tunnel --url' for instant access.
    try:
        # If you have a configuration file (recommended for persistent setup)
        command = ['cloudflared', 'tunnel', 'run', 'TUNNEL_UUID_HERE'] 

        # OR, if you are using the direct URL feature for temporary exposure:
        command = [
            'cloudflared', 
            'tunnel', 
            '--url', 
            f'http://localhost:{LOCAL_SERVICE_PORT}'
        ]

        print("--- Running Tunnel ---")

        # Run the command in a separate thread to keep the main program responsive
        tunnel_process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        return tunnel_process

    except FileNotFoundError:
        print("ERROR: 'cloudflared' command not found. Ensure Cloudflare is installed and in your PATH.")
        return None
    except Exception as e:
        print(f"An error occurred while starting Cloudflare: {e}")
        return None

def process_url_and_generate_link(input_url):
    """
    This function integrates the 'Ghost' logic with the Cloudflare service.

    In a real scenario, you would:
    1. Use BeautifulSoup/Requests (from Ghost repo) to analyze/fetch the content of input_url.
    2. Serve that content locally on a specific port (e.g., start a Flask server on 8000).
    3. The tunnel automatically exposes that local server.
    """
    print(f"\n[Processing] Analyzing incoming URL: {input_url}")

    # --- Integration Point for Ghost Logic ---
    # Placeholder: If Ghost fetches the URL, it should output the content 
    # which we then serve locally.

    # Example: Simulating content fetching
    try:
        import requests
        response = requests.get(input_url, timeout=10)
        print(f"Successfully fetched content from {input_url}. Status: {response.status_code}")
        # In a full implementation, you would save response.text or serve it.
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None

    # --- Cloudflare Link Generation ---
    # If using 'cloudflared tunnel --url http://localhost:8000', 
    # the tunnel command itself outputs the public URL in its stdout/logs.
    # For simplicity, if you use the URL method, you often need to query Cloudflare API 
    # or rely on the output of the tunnel command to get the dynamic URL.

    # Assuming the tunnel starts and provides a specific subdomain:
    # (You must replace this with the actual dynamic link provided by Cloudflare)
    public_cf_link = f"https://your-custom-domain.com/ghost/{input_url.replace('/', '_')}"

    print("\n=========================================================")
    print(f"✅ Success! The generated publicly accessible Cloudflare Link is:")
    print(f"🔗 {public_cf_link}")
    print("=========================================================")
    return public_cf_link

def main():
    parser = argparse.ArgumentParser(description="Run Ghost tool to create a public Cloudflare link.")
    parser.add_argument("url", type=str, help="The Vitium URL you want to expose.")
    args = parser.parse_args()

    # 1. Start Tunnel Service
    tunnel_process = start_cloudflared_tunnel()

    if tunnel_process:
        try:
            # Wait a moment for the tunnel to fully initialize and map the URL
            print("Waiting 5 seconds for Cloudflare Tunnel to stabilize...")
            time.sleep(5)

            # 2. Process and Generate Link
            final_link = process_url_and_generate_link(args.url)

            if final_link:
                print("\n--- COMPLETE ---")
                print("The link is ready to send to Vitium.")

        finally:
            # 3. Cleanup (Stop the tunnel)
            print("\n[Cleanup] Stopping Cloudflare Tunnel...")
            tunnel_process.terminate()
            tunnel_process.wait()
            print("Tunnel stopped successfully.")
    else:
        print("\nCannot proceed without a functional Cloudflare Tunnel.")

if __name__ == "__main__":
    main()