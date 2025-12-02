import threading
import socket
import os
import time
import logging
from typing import Optional

class FileHandlerThread(threading.Thread):
    def __init__(self, client_socket: socket.socket, client_address: tuple, filename: str, buffer_size: int = 1000, delay: float = 0.2):
        threading.Thread.__init__(self)
        self.client_socket = client_socket
        self.client_address = client_address
        self.filename = filename
        self.buffer_size = buffer_size
        self.delay = delay
        self.transferred_bytes = 0
        self.total_bytes = 0
        self.logger = logging.getLogger(f"FileHandler-{os.path.basename(filename)}")
        
    def run(self):
        """Main thread execution - handles file transfer to client"""
        try:
            self.logger.info(f"Starting file transfer for {self.filename} to {self.client_address}")
            
            if not os.path.exists(self.filename):
                error_msg = f"ERROR: File '{os.path.basename(self.filename)}' not found"
                self.client_socket.send(error_msg.encode())
                self.logger.error(f"File not found: {self.filename}")
                return
            
            file_size = os.path.getsize(self.filename)
            self.total_bytes = file_size
            
            file_info = f"OK:{file_size}:{os.path.basename(self.filename)}"
            self.client_socket.send(file_info.encode())
            
            with open(self.filename, 'rb') as file:
                while True:
                    chunk = file.read(self.buffer_size)
                    if not chunk:
                        break
                    
                    self.client_socket.send(chunk)
                    self.transferred_bytes += len(chunk)
                    
                    time.sleep(self.delay)
                    
                    self.logger.debug(f"Sent {self.transferred_bytes}/{file_size} bytes")
            
            self.logger.info(f"File transfer completed: {self.filename} ({self.transferred_bytes} bytes)")
            
        except Exception as e:
            self.logger.error(f"Error transferring file {self.filename}: {str(e)}")
            try:
                self.client_socket.send(f"ERROR:{str(e)}".encode())
            except:
                pass
        finally:
            self.client_socket.close()
    
    def get_progress(self):
        """Get transfer progress percentage"""
        if self.total_bytes == 0:
            return 0
        return (self.transferred_bytes / self.total_bytes) * 100