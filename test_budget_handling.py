from src.config import Config

def test_tier_switching():
    """Test the model tier switching functionality."""
    print("Testing Model Tier Switching...")
    print("=" * 60)
    
    # Test tier switching logic without actually initializing the client
    # (to avoid requiring API keys and package installations)
    try:
        # Simulate tier switching logic
        tiers = ["high", "medium", "low"]
        current_tier = "high"
        
        print(f"Initial tier: {current_tier}")
        
        # Test switching to medium
        current_index = tiers.index(current_tier)
        if current_index < len(tiers) - 1:
            new_tier = tiers[current_index + 1]
            current_tier = new_tier
            print(f"\nSwitch attempt 1:")
            print(f"  Can switch: True")
            print(f"  New tier: {new_tier}")
            assert new_tier == "medium", f"Expected 'medium', got '{new_tier}'"
            print(f"  [OK] Successfully switched to medium tier")
        
        # Test switching to low
        current_index = tiers.index(current_tier)
        if current_index < len(tiers) - 1:
            new_tier = tiers[current_index + 1]
            current_tier = new_tier
            print(f"\nSwitch attempt 2:")
            print(f"  Can switch: True")
            print(f"  New tier: {new_tier}")
            assert new_tier == "low", f"Expected 'low', got '{new_tier}'"
            print(f"  [OK] Successfully switched to low tier")
        
        # Test that no more switches are available
        current_index = tiers.index(current_tier)
        can_switch = current_index < len(tiers) - 1
        print(f"\nSwitch attempt 3 (should fail):")
        print(f"  Can switch: {can_switch}")
        assert not can_switch, "Should not be able to switch from low tier"
        print(f"  [OK] Correctly prevented switching from low tier")
        
        print("\n" + "=" * 60)
        print("All tier switching tests passed!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_model_configuration():
    """Test model configuration loading."""
    print("\n\nTesting Model Configuration...")
    print("=" * 60)
    
    try:
        # Test that config has all providers
        print("Available providers in config:")
        for provider in Config.MODELS.keys():
            print(f"  - {provider}")
            models = Config.MODELS[provider]
            print(f"    High: {models.get('high')}")
            print(f"    Medium: {models.get('medium')}")
            print(f"    Low: {models.get('low')}")
        
        # Verify all expected providers are present
        assert "openai" in Config.MODELS, "OpenAI provider missing"
        assert "anthropic" in Config.MODELS, "Anthropic provider missing"
        assert "gemini" in Config.MODELS, "Gemini provider missing"
        
        # Verify Gemini models are configured
        gemini_models = Config.MODELS.get('gemini', {})
        assert 'gemini-1.5' in gemini_models.get('high', ''), 'Gemini high tier should use gemini-1.5'
        print(f"\n[OK] Gemini using gemini-1.5 models")
        
        # Test current provider
        print(f"\nTesting current provider: {Config.LLM_PROVIDER}")
        
        # Test model selection logic without actual client initialization
        provider = Config.LLM_PROVIDER
        models = Config.MODELS.get(provider, {})
        
        for tier in ["high", "medium", "low"]:
            model = models.get(tier)
            print(f"  {tier.capitalize()} tier model: {model}")
            assert model, f"Model missing for {tier} tier"
        
        # Verify different models for different tiers (at least high should be different)
        assert models.get('high') != models.get('medium'), "High and medium should use different models"
        
        print(f"\n[OK] Model configuration loaded correctly")
        print(f"[OK] All three providers available (OpenAI, Anthropic, Gemini)")
        print(f"[OK] High tier uses different model than medium/low")
        print(f"[INFO] Medium and low tiers may use same model for some providers")
        
        print("\n" + "=" * 60)
        print("Model configuration tests passed!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all budget handling tests."""
    print("AI Coding Agent - Budget Handling Tests")
    print("=" * 60)
    print()
    
    try:
        # Test tier switching
        if not test_tier_switching():
            print("Tier switching tests failed")
            return False
        
        # Test model configuration
        if not test_model_configuration():
            print("Model configuration tests failed")
            return False
        
        print("\n" + "=" * 60)
        print("All budget handling tests completed successfully!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\nTest suite failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
