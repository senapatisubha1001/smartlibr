// QR Code Scanner functionality
class QRScanner {
    constructor() {
        this.scanner = null;
        this.html5QrcodeScanner = null;
        this.isScanning = false;
    }

    async initScanner(containerId, onScanSuccess, onScanFailure) {
        try {
            // Check if Html5Qrcode is available
            if (typeof Html5Qrcode === 'undefined') {
                console.error('Html5Qrcode library not loaded!');
                return;
            }

            this.html5QrcodeScanner = new Html5Qrcode(containerId);
            
            const config = {
                fps: 10,
                qrbox: { width: 250, height: 250 },
                aspectRatio: 1.0
            };

            await this.html5QrcodeScanner.start(
                { facingMode: "environment" },
                config,
                onScanSuccess,
                onScanFailure
            );

            this.isScanning = true;
            console.log('QR Scanner initialized successfully');
        } catch (error) {
            console.error('Failed to initialize QR scanner:', error);
            alert('Failed to initialize QR scanner. Please check camera permissions.');
        }
    }

    async stopScanner() {
        if (this.html5QrcodeScanner && this.isScanning) {
            try {
                await this.html5QrcodeScanner.stop();
                this.isScanning = false;
                console.log('QR Scanner stopped');
            } catch (error) {
                console.error('Error stopping scanner:', error);
            }
        }
    }

    async toggleScanner(containerId, onScanSuccess, onScanFailure) {
        if (this.isScanning) {
            await this.stopScanner();
            document.getElementById(containerId).style.display = 'none';
        } else {
            document.getElementById(containerId).style.display = 'block';
            await this.initScanner(containerId, onScanSuccess, onScanFailure);
        }
    }
}

// Initialize global scanner
const qrScanner = new QRScanner();

// Handle QR code scan result
function handleQRCodeScan(decodedText) {
    // Play beep sound
    const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdH2LkpGKgHRpaGx2g42UlI2BesJYZ2Jval1xdoqTlI2CdWdla3B+i5SUjYJ1Z2VrcH6MlJONgnZnZWtwfY2Vk42Ddmdla3B9jZWTjYN2Z2VrcH6OlZONg3ZnZWtwfI6Vk42Ddmdla3B9j5WTjYN2Z2VrcH2PlZONg3ZnZWtwfY+Vk42Ddmdla3B9kZWTjYN2Z2VrcH2RlZONg3ZnZWtwfZKVk42Ddmdla3B9kpWTjYN2Z2VrcH2TlZONg3ZnZWtwfZSVk42Ddmdla3B9lJWTjYN2Z2VrcH2VlZONg3ZnZWtwfZaVk42Ddmdla3B9l5WTjYN2Z2VrcH2YlZONg3ZnZWtwfZmVk42Ddmdla3B9mpWTjYN2Z2VrcH2blZONg3ZnZWtwfZyVk42Ddmdla3B9nZWTjYN2Z2VrcH2elZONg3ZnZWtwfZ+Vk42Ddmdla3B9oJWTjYN2Z2VrcH2hlZONg3ZnZWtwfaKVk42Ddmdla3B9pJWTjYN2Z2VrcH2llZONg3ZnZWtwfaaVk42Ddmdla3B9p5WTjYN2Z2VrcH2olZONg3ZnZWtwfaqVk42Ddmdla3B9rJWTjYN2Z2VrcH2tlZONg3ZnZWtwfa+Vk42Ddmdla3B9sZWTjYN2Z2VrcH2ylZONg3ZnZWtwfbOVk42Ddmdla3B9tJWTjYN2Z2VrcH21lZONg3ZnZWtwfbWVk42Ddmdla3B9tpWTjYN2Z2VrcH23lZONg3ZnZWtwfbeVk42Ddmdla3B9uJWTjYN2Z2VrcH25lZONg3ZnZWtwfbqVk42Ddmdla3B9u5WTjYN2Z2VrcH28lZONg3ZnZWtwfb2Vk42Ddmdla3B9vpWTjYN2Z2VrcH3AlZONg3ZnZWtwfcGVk42Ddmdla3B9wpWTjYN2Z2VrcH3DlZONg3ZnZWtwfcSVk42Ddmdla3B9xZWTjYN2Z2VrcH3GlZONg3ZnZWtwfcf');
    audio.play().catch(e => console.log('Audio play failed:', e));

    // Parse the URL from QR code
    try {
        const url = new URL(decodedText, window.location.origin);
        const pathParts = url.pathname.split('/').filter(part => part);
        
        // Check if it's a book URL (e.g., /books/1/)
        if (pathParts[0] === 'books' && pathParts.length >= 2) {
            const bookId = pathParts[1];
            
            // Stop scanner
            qrScanner.stopScanner();
            
            // Hide scanner modal
            const scannerModal = document.getElementById('qr-scanner-modal');
            if (scannerModal) {
                scannerModal.classList.add('hidden');
            }

            // Show confirmation dialog
            if (confirm('Book detected! Do you want to request this book?')) {
                // Redirect to book request page
                window.location.href = `/books/${bookId}/request/`;
            }
        } else {
            alert('Invalid book QR code. Please scan a valid book QR code.');
        }
    } catch (error) {
        console.error('Error parsing QR code:', error);
        alert('Invalid QR code format. Please scan a valid book QR code.');
    }
}

// Start QR scanner
function startQRScanner() {
    const scannerModal = document.getElementById('qr-scanner-modal');
    const qrReader = document.getElementById('qr-reader');
    
    if (scannerModal) {
        scannerModal.classList.remove('hidden');
        
        // Initialize scanner after modal is shown
        setTimeout(() => {
            qrScanner.initScanner(
                'qr-reader',
                handleQRCodeScan,
                (errorMessage) => {
                    // Scan failure - this is called frequently when no QR code is detected
                    // Don't show errors for normal scanning failures
                }
            );
        }, 300);
    }
}

// Stop QR scanner
function stopQRScanner() {
    const scannerModal = document.getElementById('qr-scanner-modal');
    
    qrScanner.stopScanner().then(() => {
        if (scannerModal) {
            scannerModal.classList.add('hidden');
        }
    });
}

// Make functions globally accessible
window.startQRScanner = startQRScanner;
window.stopQRScanner = stopQRScanner;
window.handleQRCodeScan = handleQRCodeScan;
