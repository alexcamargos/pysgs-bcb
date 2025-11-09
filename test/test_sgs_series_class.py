#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_sgs_series_class.py
#  Version: 0.0.1
#
#  Summary: pySGS-Bcb
#           Biblioteca Python para consulta de séries temporais da API SGS
#           do Banco Central do Brasil.
#
#  Author: Alexsander Lopes Camargos
#  Author-email: alcamargos@vivaldi.net
#
#  License: MIT
# ------------------------------------------------------------------------------

"""Unit tests for the SGSCode class."""

import pytest

from sgs.series import SGSCode


class TestSGSCode:
    """Test suite for the SGSCode class."""

    @pytest.fixture
    def sgs_code_simple(self):
        """Fixture for a simple SGSCode instance without a name."""

        return SGSCode(code=123)

    @pytest.fixture
    def sgs_code_with_name(self):
        """Fixture for an SGSCode instance with a name."""

        return SGSCode(code=432, name='Taxa de juros - Meta Selic definida pelo Copom')

    # Testes de criação e sucesso
    def test_creation_with_int_code(self):
        """Should create an instance with an integer code."""

        sgs_code = SGSCode(code=432)

        assert sgs_code.code == '432'
        assert sgs_code.name is None

    def test_creation_with_str_code(self):
        """Should create an instance with a string code."""

        sgs_code = SGSCode(code='432')

        assert sgs_code.code == '432'
        assert sgs_code.name is None

    def test_creation_with_name(self, sgs_code_with_name):
        """Should create an instance with a code and a name."""

        assert sgs_code_with_name.code == '432'
        assert sgs_code_with_name.name == 'Taxa de juros - Meta Selic definida pelo Copom'

    def test_creation_strips_whitespace_from_code(self):
        """Should strip leading/trailing whitespace from the code."""

        sgs_code = SGSCode(code='  432  ', name='Taxa de juros - Meta Selic definida pelo Copom')

        assert sgs_code.code == '432'

    def test_properties_return_correct_values(self, sgs_code_with_name):
        """Should return the correct values from properties."""

        assert sgs_code_with_name.code == "432"
        assert sgs_code_with_name.name == "Taxa de juros - Meta Selic definida pelo Copom"

    @pytest.mark.parametrize(
        "invalid_code, expected_type_name",
        [
            ([432], "list"),
            ({"code": 432}, "dict"),
            (None, "NoneType"),
        ],
    )
    def test_creation_raises_type_error_for_invalid_type(self, invalid_code, expected_type_name):
        """Should raise TypeError for unsupported code types."""

        expected_message = f"code must be of type str or int, not {expected_type_name}"

        with pytest.raises(TypeError, match=expected_message):
            SGSCode(code=invalid_code)

    @pytest.mark.parametrize("invalid_code", ["", "   "])
    def test_creation_raises_value_error_for_empty_or_whitespace_code(self, invalid_code):
        """Should raise ValueError for empty or whitespace-only codes."""

        with pytest.raises(ValueError, match="code cannot be empty or contain only whitespace"):
            SGSCode(code=invalid_code)

    def test_repr_method(self):
        """Should return the official, unambiguous string representation."""

        sgs_code = SGSCode(code=13521, name='Meta para a inflação')
        expected_repr = 'SGSCode(code="13521", name="Meta para a inflação")'
    
        assert repr(sgs_code) == expected_repr

    def test_repr_method_without_name(self, sgs_code_simple):
        """Should correctly represent the object when the name is None."""

        expected_repr = 'SGSCode(code="123", name="None")'

        assert repr(sgs_code_simple) == expected_repr

    def test_str_method_with_name(self):
        """Should return a user-friendly string with code and name."""

        sgs_code = SGSCode(code=433, name='Índice nacional de preços ao consumidor-amplo (IPCA)')

        assert str(sgs_code) == '433 - Índice nacional de preços ao consumidor-amplo (IPCA)'

    def test_str_method_without_name(self, sgs_code_simple):
        """Should return only the code when the name is not provided."""

        assert str(sgs_code_simple) == '123'

    def test_properties_are_read_only(self, sgs_code_simple):
        """Should raise AttributeError when trying to set properties."""
        
        with pytest.raises(AttributeError):
            sgs_code_simple.code = '2'

        with pytest.raises(AttributeError):
            sgs_code_simple.name = 'New Name'
