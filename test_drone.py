#!/usr/bin/env python3
"""
Simple test script to verify djitellopy installation and basic functionality
"""

from djitellopy import Tello
import time

def test_drone_connection():
    """Test basic drone connection without flying"""
    print("Testing djitellopy installation...")
    
    try:
        # Create drone object
        drone = Tello()
        print("✓ Tello object created successfully")
        
        # Try to connect (this will only work if drone is connected via WiFi)
        print("Attempting to connect to drone...")
        drone.connect()
        print("✓ Connected to drone successfully!")
        
        # Get battery level
        battery = drone.get_battery()
        print(f"✓ Battery level: {battery}%")
        
        # Get drone temperature
        temp = drone.get_temperature()
        print(f"✓ Drone temperature: {temp}°C")
        
        print("\n🎉 All tests passed! djitellopy is working correctly.")
        return True
        
    except Exception as e:
        print(f"⚠️  Connection test failed: {e}")
        print("This is normal if no drone is connected via WiFi.")
        print("The library is still installed correctly.")
        return False

def test_library_imports():
    """Test that all required libraries can be imported"""
    print("Testing library imports...")
    
    try:
        import cv2
        print("✓ OpenCV imported successfully")
    except ImportError as e:
        print(f"✗ OpenCV import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("✓ NumPy imported successfully")
    except ImportError as e:
        print(f"✗ NumPy import failed: {e}")
        return False
    
    try:
        from djitellopy import Tello
        print("✓ djitellopy imported successfully")
    except ImportError as e:
        print(f"✗ djitellopy import failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("DJITELLOPY INSTALLATION TEST")
    print("=" * 50)
    
    # Test imports first
    if test_library_imports():
        print("\n" + "=" * 30)
        print("DRONE CONNECTION TEST")
        print("=" * 30)
        test_drone_connection()
    else:
        print("\n❌ Library import tests failed. Please check your installation.")
    
    print("\n" + "=" * 50)
    print("Test completed!")
    print("=" * 50) 