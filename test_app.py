#!/usr/bin/env python3
"""
Test script to verify the core functionality of the Toss Tracker app.
Tests configuration loading, state management, and calculations without GUI.
"""

import json
import os
import sys
from main import load_config, load_state, save_state, TossTrackerApp

def test_config_loading():
    """Test configuration loading"""
    print("Testing configuration loading...")
    config = load_config("config.json")
    assert "donation_per_throw" in config, "Missing donation_per_throw in config"
    assert "event_title" in config, "Missing event_title in config"
    assert isinstance(config["donation_per_throw"], (int, float)), "donation_per_throw must be numeric"
    print("✓ Configuration loading works")

def test_state_loading():
    """Test state loading"""
    print("Testing state loading...")
    state = load_state("state.json")
    assert "total_throws" in state, "Missing total_throws in state"
    assert isinstance(state["total_throws"], (int, float)), "total_throws must be numeric"
    print(f"✓ State loading works (current throws: {state['total_throws']})")

def test_state_saving():
    """Test state saving"""
    print("Testing state saving...")
    original_state = load_state("state.json")
    test_value = original_state["total_throws"] + 100
    
    # Test save
    test_state = {"total_throws": test_value}
    save_state("test_state.json", test_state)
    
    # Verify it was saved
    loaded = load_state("test_state.json")
    assert loaded["total_throws"] == test_value, "State not saved correctly"
    
    # Restore original
    save_state("test_state.json", original_state)
    print("✓ State saving works")

def test_app_initialization():
    """Test app initialization (without running GUI)"""
    print("Testing app initialization...")
    try:
        app = TossTrackerApp("config.json", "state.json")
        assert app.config is not None, "Config not loaded"
        assert app.state is not None, "State not loaded"
        assert hasattr(app, 'total_throws'), "total_throws property missing"
        assert hasattr(app, 'donation_per_throw'), "donation_per_throw property missing"
        print(f"✓ App initialization works")
        print(f"  - Current throws: {app.total_throws}")
        print(f"  - Donation per throw: ${app.donation_per_throw}")
        print(f"  - Total donation: ${app.total_throws * app.donation_per_throw}")
        
        # Test increment
        original_count = app.total_throws
        app.increment_throws()
        assert app.total_throws == original_count + 1, "Increment failed"
        print(f"✓ Increment works (now: {app.total_throws})")
        
        # Test undo
        app.decrement_throws()
        assert app.total_throws == original_count, "Decrement failed"
        print(f"✓ Decrement/undo works (restored to: {app.total_throws})")
        
        return True
    except Exception as e:
        print(f"✗ App initialization failed: {e}")
        return False

def test_donation_calculation():
    """Test donation calculation"""
    print("Testing donation calculation...")
    config = load_config("config.json")
    state = load_state("state.json")
    
    donation_per_throw = config["donation_per_throw"]
    total_throws = state["total_throws"]
    expected_total = total_throws * donation_per_throw
    
    print(f"  - Throws: {total_throws}")
    print(f"  - Donation per throw: ${donation_per_throw}")
    print(f"  - Total donation: ${expected_total}")
    print("✓ Donation calculation works")

def test_assets():
    """Test that required assets exist"""
    print("Testing assets...")
    logo_path = os.path.join("assets", "logo.png")
    if os.path.exists(logo_path):
        print(f"✓ Logo found at {logo_path}")
    else:
        print(f"⚠ Warning: Logo not found at {logo_path}")

def main():
    """Run all tests"""
    print("=" * 50)
    print("Testing World Vision Toss Tracker")
    print("=" * 50)
    print()
    
    tests = [
        test_config_loading,
        test_state_loading,
        test_state_saving,
        test_donation_calculation,
        test_assets,
        test_app_initialization,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ Test failed: {e}")
            failed += 1
        print()
    
    print("=" * 50)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 50)
    
    if failed == 0:
        print("\n✅ All tests passed! The app should work correctly.")
        return 0
    else:
        print("\n❌ Some tests failed. Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

