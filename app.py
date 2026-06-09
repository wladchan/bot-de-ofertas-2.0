from flask import Flask, render_template, jsonify, request
import subprocess, os, json, threading, time, signal, sys
import pandas as pd

app = Flask(__name__)
LOCK = threading.Lock()
SCAN_PROC = None
LOGS = []

def read_process_output(proc):
    """Reads stdout from the process and appends to LOGS list."""
    global LOGS
    try:
        for line in iter(proc.stdout.readline, ''):
            if line:
                with LOCK:
                    LOGS.append(line)
                    if len(LOGS) > 300: LOGS.pop(0) # Keep last 300 lines
    except Exception as e:
        print(f"Error reading process output: {e}")
    finally:
        if proc.stdout: proc.stdout.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start():
    global SCAN_PROC
    data = request.get_json(silent=True) or {}
    
    cmd = [sys.executable, 'universal_scan.py']
    if data.get('region_recife'):
        cmd.append('--recife')

    with LOCK:
        if SCAN_PROC and SCAN_PROC.poll() is None:
            return jsonify({'status': 'já rodando'})
        
        # Reset logs on new start
        global LOGS
        LOGS = []
        
        # Run with -u for unbuffered output
        cmd.insert(1, '-u') 
        
        try:
            # Create subprocess with stdout pipe
            # encoding='utf-8' and errors='replace' to avoid crashing on weird chas
            SCAN_PROC = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                encoding='utf-8',
                errors='replace'
            )
            
            # Start thread to read output
            t = threading.Thread(target=read_process_output, args=(SCAN_PROC,), daemon=True)
            t.start()
            
        except Exception as e:
            return jsonify({'status': f'erro ao iniciar: {str(e)}'}), 500

    return jsonify({'status': 'iniciado'})

@app.route('/api/stop', methods=['POST'])
def stop():
    global SCAN_PROC
    with LOCK:
        if SCAN_PROC and SCAN_PROC.poll() is None:
            SCAN_PROC.terminate()
            SCAN_PROC.wait()
    return jsonify({'status': 'parado'})

@app.route('/api/status')
def status():
    with LOCK:
        rodando = SCAN_PROC and SCAN_PROC.poll() is None
    return jsonify({'rodando': rodando})

@app.route('/api/deals')
def deals():
    csv_file = 'ofertas.csv'
    if not os.path.exists(csv_file):
        return jsonify([])
    
    try:
        # Read entire CSV is fine for small files, but tail is better if huge
        # Using pandas for robustness against commas in titles
        df = pd.read_csv(csv_file)
        if df.empty:
            return jsonify([])
        
        # Return last 10 deals, reversed (newest first)
        recent = df.tail(10).iloc[::-1]
        return jsonify(recent.to_dict(orient='records'))
    except Exception as e:
        print(f"Error reading csv: {e}")
        return jsonify([])

@app.route('/api/logs')
def get_logs():
    with LOCK:
        # Return copy of logs
        return jsonify(LOGS)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
