"""
Unit Tests for Bundling Application
Run with: pytest tests/
"""

import pytest
import numpy as np
import pandas as pd
from modules.ahp import calculate_ahp_weights
from modules.topsis import topsis_scores_from_matrix
from modules.utils import safe_divide, format_percentage


class TestAHP:
    """Test AHP calculations"""
    
    def test_calculate_ahp_weights_2x2(self):
        """Test AHP dengan 2 kriteria"""
        matrix = np.array([
            [1, 3],
            [1/3, 1]
        ])
        
        weights, cr, lambda_max = calculate_ahp_weights(matrix)
        
        assert len(weights) == 2
        assert np.isclose(weights.sum(), 1.0)
        assert cr == 0.0  # 2x2 matrix always consistent
        assert lambda_max >= 2.0
    
    def test_calculate_ahp_weights_4x4(self):
        """Test AHP dengan 4 kriteria"""
        matrix = np.array([
            [1, 3, 5, 7],
            [1/3, 1, 3, 5],
            [1/5, 1/3, 1, 3],
            [1/7, 1/5, 1/3, 1]
        ])
        
        weights, cr, lambda_max = calculate_ahp_weights(matrix)
        
        assert len(weights) == 4
        assert np.isclose(weights.sum(), 1.0)
        assert cr < 0.1  # Should be consistent
        assert all(w > 0 for w in weights)
    
    def test_ahp_weights_order(self):
        """Test bahwa weights terurut sesuai importance"""
        matrix = np.array([
            [1, 5, 9],
            [1/5, 1, 3],
            [1/9, 1/3, 1]
        ])
        
        weights, _, _ = calculate_ahp_weights(matrix)
        
        # Weight pertama harus terbesar
        assert weights[0] > weights[1]
        assert weights[1] > weights[2]


class TestTOPSIS:
    """Test TOPSIS calculations"""
    
    def test_topsis_basic(self):
        """Test TOPSIS dengan decision matrix sederhana"""
        M = np.array([
            [8, 7, 6],
            [6, 8, 7],
            [7, 6, 8]
        ])
        weights = np.array([0.4, 0.3, 0.3])
        impacts = ['+', '+', '+']
        
        scores = topsis_scores_from_matrix(M, weights, impacts)
        
        assert len(scores) == 3
        assert all(0 <= s <= 1 for s in scores)
    
    def test_topsis_with_negative_impact(self):
        """Test TOPSIS dengan kriteria cost (-)"""
        M = np.array([
            [100, 10],  # High benefit, low cost (BEST)
            [50, 20],   # Low benefit, high cost (WORST)
            [80, 15]    # Medium
        ])
        weights = np.array([0.6, 0.4])
        impacts = ['+', '-']  # Benefit, Cost
        
        scores = topsis_scores_from_matrix(M, weights, impacts)
        
        # Alternative 1 should have highest score
        assert scores[0] > scores[1]
        assert scores[0] > scores[2]
    
    def test_topsis_identical_alternatives(self):
        """Test TOPSIS dengan alternatif identik"""
        M = np.array([
            [5, 5, 5],
            [5, 5, 5],
            [5, 5, 5]
        ])
        weights = np.array([0.33, 0.33, 0.34])
        impacts = ['+', '+', '+']
        
        scores = topsis_scores_from_matrix(M, weights, impacts)
        
        # Semua scores harus sama (atau sangat dekat)
        assert np.allclose(scores, scores[0], atol=0.01)


class TestUtils:
    """Test utility functions"""
    
    def test_safe_divide_normal(self):
        """Test safe divide dengan nilai normal"""
        result = safe_divide(10, 2)
        assert result == 5.0
    
    def test_safe_divide_by_zero(self):
        """Test safe divide dengan zero division"""
        result = safe_divide(10, 0, default=999)
        assert result == 999
    
    def test_format_percentage(self):
        """Test format percentage"""
        assert format_percentage(0.123, decimals=1) == "12.3%"
        assert format_percentage(0.5, decimals=0) == "50%"
        assert format_percentage(1.0, decimals=2) == "100.00%"


class TestDataValidation:
    """Test data validation"""
    
    def test_valid_dataframe_columns(self):
        """Test validasi kolom DataFrame"""
        from modules.utils import validate_dataframe_columns
        
        df = pd.DataFrame({
            'FAKTUR': ['A', 'B'],
            'NAMA PRODUK': ['X', 'Y'],
            'QTY': [1, 2],
            'KATEGORI': ['K1', 'K2']
        })
        
        required = ['FAKTUR', 'NAMA PRODUK', 'QTY', 'KATEGORI']
        is_valid, missing = validate_dataframe_columns(df, required)
        
        assert is_valid
        assert len(missing) == 0
    
    def test_invalid_dataframe_columns(self):
        """Test validasi dengan kolom kurang"""
        from modules.utils import validate_dataframe_columns
        
        df = pd.DataFrame({
            'FAKTUR': ['A', 'B'],
            'NAMA PRODUK': ['X', 'Y']
        })
        
        required = ['FAKTUR', 'NAMA PRODUK', 'QTY', 'KATEGORI']
        is_valid, missing = validate_dataframe_columns(df, required)
        
        assert not is_valid
        assert 'QTY' in missing
        assert 'KATEGORI' in missing


class TestBundlingLogic:
    """Test bundling generation logic"""
    
    def test_diversify_logic(self):
        """Test diversifikasi bundling"""
        # Create sample bundling data
        df_bundles = pd.DataFrame({
            'Kategori_A': ['A', 'A', 'A', 'B', 'B'],
            'Kategori_B': ['B', 'B', 'B', 'C', 'C'],
            'Produk_A': ['P1', 'P2', 'P3', 'P4', 'P5'],
            'Produk_B': ['Q1', 'Q2', 'Q3', 'Q4', 'Q5'],
            'Topsis_Score': [0.9, 0.8, 0.7, 0.6, 0.5]
        })
        
        # Mock diversify (simplified version)
        df_bundles['Category_Pair'] = df_bundles.apply(
            lambda r: tuple(sorted([r['Kategori_A'], r['Kategori_B']])),
            axis=1
        )
        
        max_per_pair = 2
        diversified = []
        pair_count = {}
        
        for _, row in df_bundles.iterrows():
            pair = row['Category_Pair']
            if pair not in pair_count:
                pair_count[pair] = 0
            
            if pair_count[pair] < max_per_pair:
                diversified.append(row)
                pair_count[pair] += 1
        
        df_diversified = pd.DataFrame(diversified)
        
        # Should have max 2 per pair
        assert len(df_diversified) == 4  # 2 from A-B, 2 from B-C
        
        pair_counts = df_diversified['Category_Pair'].value_counts()
        assert all(count <= max_per_pair for count in pair_counts.values())


# Fixtures for testing
@pytest.fixture
def sample_transaction_data():
    """Sample transaction data for testing"""
    return pd.DataFrame({
        'FAKTUR': ['F1', 'F1', 'F2', 'F2', 'F3'],
        'NAMA PRODUK': ['Aqua', 'Roti', 'Aqua', 'Susu', 'Roti'],
        'QTY': [2, 1, 1, 2, 3],
        'KATEGORI': ['Minuman', 'Makanan', 'Minuman', 'Minuman', 'Makanan'],
        'HARGA JUAL': [3000, 5000, 3000, 8000, 5000],
        'HARGA POKOK': [2500, 4000, 2500, 6000, 4000]
    })


@pytest.fixture
def sample_ahp_matrix():
    """Sample AHP matrix for testing"""
    return np.array([
        [1, 3, 5, 7],
        [1/3, 1, 3, 5],
        [1/5, 1/3, 1, 3],
        [1/7, 1/5, 1/3, 1]
    ])


# Integration Tests
class TestIntegration:
    """Integration tests untuk full workflow"""
    
    def test_ahp_to_topsis_pipeline(self, sample_ahp_matrix):
        """Test pipeline dari AHP ke TOPSIS"""
        # Step 1: Calculate AHP weights
        weights, cr, _ = calculate_ahp_weights(sample_ahp_matrix)
        
        assert cr < 0.1  # Consistent
        
        # Step 2: Use weights in TOPSIS
        decision_matrix = np.array([
            [0.5, 0.6, 0.7, 100],
            [0.6, 0.7, 0.8, 120],
            [0.7, 0.8, 0.9, 110]
        ])
        
        impacts = ['+', '+', '+', '+']
        scores = topsis_scores_from_matrix(decision_matrix, weights, impacts)
        
        # Should get valid scores
        assert len(scores) == 3
        assert all(0 <= s <= 1 for s in scores)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
