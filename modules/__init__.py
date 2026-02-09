"""
Modules package
"""

from .ahp import calculate_ahp_weights, create_pairwise_matrix_ui, display_ahp_weights, get_default_weights
from .topsis import topsis_scores_from_matrix, apply_topsis_ranking, display_topsis_summary
from .data_loader import load_dataset, get_data_summary
from .mining import (
    build_basket_bool,
    compute_product_stats,
    analyze_category_pairs,
    classify_products_in_categories
)
from .bundling import (
    generate_category_based_bundles,
    validate_bundling_categories,
    diversify_top_results
)
from .utils import (
    initialize_session_state,
    reset_session_state,
    get_session_value,
    set_session_value,
    format_number,
    format_percentage,
    format_currency,
    create_download_button
)

__all__ = [
    # AHP
    'calculate_ahp_weights',
    'create_pairwise_matrix_ui',
    'display_ahp_weights',
    'get_default_weights',
    
    # TOPSIS
    'topsis_scores_from_matrix',
    'apply_topsis_ranking',
    'display_topsis_summary',
    
    # Data Loader
    'load_dataset',
    'get_data_summary',
    
    # Mining
    'build_basket_bool',
    'compute_product_stats',
    'analyze_category_pairs',
    'classify_products_in_categories',
    
    # Bundling
    'generate_category_based_bundles',
    'validate_bundling_categories',
    'diversify_top_results',
    
    # Utils
    'initialize_session_state',
    'reset_session_state',
    'get_session_value',
    'set_session_value',
    'format_number',
    'format_percentage',
    'format_currency',
    'create_download_button',
]
