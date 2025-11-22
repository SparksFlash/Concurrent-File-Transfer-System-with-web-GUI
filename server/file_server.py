import socket
import threading
import logging
import os
import time
from typing import Dict, List
from server.file_handler import FileHandlerThread

class ConcurrentFileServer:
    def __init__(self, host='localhost', port=8888, file_directory='uploads'):
        self.host = host
        self.port = port
        self.file_directory = file_directory
        self.running = False
        self.server_socket = None
        self.active_threads: Dict[str, FileHandlerThread] = {}
        self.connection_stats = {
            'total_connections': 0,
            'successful_transfers': 0,
            'failed_transfers': 0
        }
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('file_server.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger("FileServer")
        
    def start_server(self):
        """Start the concurrent file server"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(10)  # Increased backlog
            
            self.running = True
            self.logger.info(f"🚀 File Server started on {self.host}:{self.port}")
            self.logger.info(f"📁 Serving files from: {os.path.abspath(self.file_directory)}")
            
            while self.running:
                try:
                    client_socket, client_address = self.server_socket.accept()
                    self.connection_stats['total_connections'] += 1
                    self.logger.info(f"🔗 New connection from {client_address}")
                    
                    # Receive filename from client
                    filename_data = client_socket.recv(1024).decode().strip()
                    if not filename_data:
                        client_socket.close()
                        continue
                    
                    # Create full file path
                    full_path = os.path.join(self.file_directory, filename_data)
                    thread_id = f"{client_address[0]}_{int(time.time())}"
                    
                    # Create and start handler thread
                    handler = FileHandlerThread(
                        client_socket, 
                        client_address, 
                        full_path,
                        buffer_size=1000,
                        delay=0.2
                    )
                    handler.start()
                    self.active_threads[thread_id] = handler
                    
                    # Clean up finished threads
                    self._cleanup_threads()
                    
                except socket.error as e:
                    if self.running:
                        self.logger.error(f"Socket error: {e}")
                    
        except Exception as e:
            self.logger.error(f"Server error: {e}")
        finally:
            self.stop_server()
    
    def _cleanup_threads(self):
        """Clean up finished threads and update statistics"""
        finished_threads = []
        for thread_id, thread in self.active_threads.items():
            if not thread.is_alive():
                finished_threads.append(thread_id)
                if thread.transferred_bytes == thread.total_bytes and thread.total_bytes > 0:
                    self.connection_stats['successful_transfers'] += 1
                else:
                    self.connection_stats['failed_transfers'] += 1
        
        for thread_id in finished_threads:
            del self.active_threads[thread_id]
            
    def stop_server(self):
        """Stop the file server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        
        # Wait for active threads to complete (with timeout)
        for thread_id, thread in self.active_threads.items():
            if thread.is_alive():
                thread.join(timeout=5)
                
        self.logger.info("🛑 File server stopped")
        
    def get_server_status(self):
        """Get comprehensive server status information"""
        active_transfers = []
        for thread_id, thread in self.active_threads.items():
            if thread.is_alive():
                active_transfers.append({
                    'filename': os.path.basename(thread.filename),
                    'progress': thread.get_progress(),
                    'transferred': thread.transferred_bytes,
                    'total': thread.total_bytes,
                    'client': thread.client_address[0]
                })
        
        return {
            'running': self.running,
            'host': self.host,
            'port': self.port,
            'active_threads': len(active_transfers),
            'file_directory': self.file_directory,
            'active_transfers': active_transfers,
            'statistics': self.connection_stats.copy()
        }