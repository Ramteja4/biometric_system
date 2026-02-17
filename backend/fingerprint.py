"""
Fingerprint processing and template generation.
Converts fingerprint data to secure templates for storage and matching.
"""

import hashlib
import json
import base64
import random
from typing import Dict, List, Tuple


class FingerprintProcessor:
    """Processes fingerprint data and creates secure templates."""
    
    @staticmethod
    def extract_features(fingerprint_data: Dict) -> Dict:
        """
        Extract features from fingerprint data.
        In a real system, this would use actual fingerprint SDK.
        For this implementation, we create a template from the provided data.
        
        Args:
            fingerprint_data: Dictionary containing fingerprint information
            
        Returns:
            Dictionary of extracted features
        """
        # Create a template hash from fingerprint characteristics
        # In production, this would use minutiae points, ridge patterns, etc.
        
        template = {
            'minutiae_count': fingerprint_data.get('minutiae_count', 0),
            'ridge_count': fingerprint_data.get('ridge_count', 0),
            'core_points': fingerprint_data.get('core_points', []),
            'delta_points': fingerprint_data.get('delta_points', []),
            'quality_score': fingerprint_data.get('quality_score', 0),
            'pattern_type': fingerprint_data.get('pattern_type', 'unknown')
        }
        
        return template
    
    @staticmethod
    def create_template(fingerprint_data: Dict) -> str:
        """
        Create a secure template from fingerprint data.
        
        Args:
            fingerprint_data: Raw fingerprint data dictionary
            
        Returns:
            JSON string representation of the template
        """
        features = FingerprintProcessor.extract_features(fingerprint_data)
        
        # Normalize and serialize template
        template_json = json.dumps(features, sort_keys=True)
        
        return template_json
    
    @staticmethod
    def calculate_similarity(template1: str, template2: str) -> float:
        """
        Calculate similarity score between two templates.
        Returns a value between 0.0 and 1.0.
        
        Args:
            template1: First template (JSON string)
            template2: Second template (JSON string)
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        try:
            t1 = json.loads(template1)
            t2 = json.loads(template2)
        except json.JSONDecodeError:
            return 0.0
        
        # Calculate similarity based on template features
        # This is a simplified matching algorithm
        # In production, use proper biometric matching algorithms
        
        score = 0.0
        total_weight = 0.0
        
        # Compare minutiae count (weight: 0.2)
        if 'minutiae_count' in t1 and 'minutiae_count' in t2:
            weight = 0.2
            total_weight += weight
            diff = abs(t1['minutiae_count'] - t2['minutiae_count'])
            max_val = max(t1['minutiae_count'], t2['minutiae_count'], 1)
            score += weight * (1 - min(diff / max_val, 1.0))
        
        # Compare ridge count (weight: 0.2)
        if 'ridge_count' in t1 and 'ridge_count' in t2:
            weight = 0.2
            total_weight += weight
            diff = abs(t1['ridge_count'] - t2['ridge_count'])
            max_val = max(t1['ridge_count'], t2['ridge_count'], 1)
            score += weight * (1 - min(diff / max_val, 1.0))
        
        # Compare core points (weight: 0.3)
        if 'core_points' in t1 and 'core_points' in t2:
            weight = 0.3
            total_weight += weight
            core_similarity = FingerprintProcessor._compare_points(
                t1['core_points'], t2['core_points']
            )
            score += weight * core_similarity
        
        # Compare delta points (weight: 0.2)
        if 'delta_points' in t1 and 'delta_points' in t2:
            weight = 0.2
            total_weight += weight
            delta_similarity = FingerprintProcessor._compare_points(
                t1['delta_points'], t2['delta_points']
            )
            score += weight * delta_similarity
        
        # Compare quality score (weight: 0.1)
        if 'quality_score' in t1 and 'quality_score' in t2:
            weight = 0.1
            total_weight += weight
            diff = abs(t1['quality_score'] - t2['quality_score'])
            max_val = max(t1['quality_score'], t2['quality_score'], 1)
            score += weight * (1 - min(diff / max_val, 1.0))
        
        # Normalize score
        if total_weight > 0:
            score = score / total_weight
        
        return min(max(score, 0.0), 1.0)
    
    @staticmethod
    def _compare_points(points1: List, points2: List) -> float:
        """Compare two lists of points for similarity."""
        if not points1 and not points2:
            return 1.0
        if not points1 or not points2:
            return 0.0
        
        # Simple point matching (in production, use proper geometric matching)
        matches = 0
        for p1 in points1:
            for p2 in points2:
                if isinstance(p1, dict) and isinstance(p2, dict):
                    x_diff = abs(p1.get('x', 0) - p2.get('x', 0))
                    y_diff = abs(p1.get('y', 0) - p2.get('y', 0))
                    if x_diff < 5 and y_diff < 5:  # Threshold for matching
                        matches += 1
                        break
        
        return matches / max(len(points1), len(points2), 1)
    
    @staticmethod
    def generate_template_from_webauthn(webauthn_data: Dict) -> Dict:
        """
        Generate fingerprint template from WebAuthn biometric data.
        This simulates fingerprint capture from a device.
        
        Args:
            webauthn_data: WebAuthn credential data
            
        Returns:
            Template dictionary
        """
        # Extract features from WebAuthn data
        # In a real implementation, this would process actual fingerprint data
        template = {
            'minutiae_count': webauthn_data.get('minutiae_count', random.randint(20, 50)),
            'ridge_count': webauthn_data.get('ridge_count', random.randint(100, 200)),
            'core_points': webauthn_data.get('core_points', [
                {'x': random.randint(50, 200), 'y': random.randint(50, 200)}
            ]),
            'delta_points': webauthn_data.get('delta_points', [
                {'x': random.randint(100, 300), 'y': random.randint(100, 300)}
            ]),
            'quality_score': webauthn_data.get('quality_score', random.uniform(0.7, 1.0)),
            'pattern_type': webauthn_data.get('pattern_type', 'loop')
        }
        
        return template


# Global processor instance
fingerprint_processor = FingerprintProcessor()
