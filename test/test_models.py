#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_models.py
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

"""Unit tests for the SGSCode class and factory function."""

import pytest

from sgs.catalog import SGS
from sgs.models import SGSCode, sgs_code_factory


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

    @pytest.mark.parametrize(
        'code_input, name_input, expected_code, expected_name',
        [
            (432, None, '432', None),
            ('432', None, '432', None),
            ('  432  ', 'Taxa Selic', '432', 'Taxa Selic'),
            (432, 'Taxa Selic', '432', 'Taxa Selic'),
        ],
    )
    def test_initialization_and_normalization(self, code_input, name_input, expected_code, expected_name):
        """Should initialize and normalize SGSCode attributes correctly."""

        sgs_code = SGSCode(code=code_input, name=name_input)

        assert sgs_code.code == expected_code
        assert sgs_code.name == expected_name

    @pytest.mark.parametrize('invalid_code', ['', '   '])
    def test_creation_raises_value_error_for_empty_or_whitespace_code(self, invalid_code):
        """Should raise ValueError for empty or whitespace-only codes."""

        with pytest.raises(ValueError, match='code cannot be empty or contain only whitespace'):
            SGSCode(code=invalid_code)

    @pytest.mark.parametrize(
        'code, name, expected_repr',
        [
            (123, None, "SGSCode(code='123', name=None)"),
            (13521, 'Meta inflação', "SGSCode(code='13521', name='Meta inflação')"),
        ],
    )
    def test_repr_method(self, code, name, expected_repr):
        """Should return the official, unambiguous string representation."""

        sgs_code = SGSCode(code=code, name=name)

        assert repr(sgs_code) == expected_repr

    @pytest.mark.parametrize(
        'code, name, expected_str',
        [(123, None, '123'), (433, 'IPCA', '433 - IPCA')],
    )
    def test_str_method(self, code, name, expected_str):
        """Should return a user-friendly string representation."""

        sgs_code = SGSCode(code=code, name=name)

        assert str(sgs_code) == expected_str

    def test_properties_are_read_only(self, sgs_code_simple):
        """Should raise AttributeError when trying to set properties."""

        with pytest.raises(AttributeError):
            sgs_code_simple.code = '2'

        with pytest.raises(AttributeError):
            sgs_code_simple.name = 'New Name'

    def test_equality_and_hashing(self):
        """Should ensure instances with same normalized code are equal and have same hash."""

        c1 = SGSCode(123)
        c2 = SGSCode('123')
        c3 = SGSCode(' 123 ')

        assert c1 == c2 == c3
        assert hash(c1) == hash(c2) == hash(c3)
        assert len({c1, c2, c3}) == 1

    def test_inequality(self):
        """Should ensure instances with different attributes are not equal."""

        assert SGSCode(123) != SGSCode(124)
        assert SGSCode(123, 'Name') != SGSCode(123, 'Other Name')


class TestSGSCodeFactory:
    """Test suite for the sgs_code_factory function."""

    @pytest.mark.parametrize(
        'input_data, expected_code, expected_name',
        [
            (123, '123', None),
            ('456', '456', None),
            ((789, None), '789', None),
            (
                SGSCode(432, 'Taxa de juros - Meta Selic definida pelo Copom'),
                '432',
                'Taxa de juros - Meta Selic definida pelo Copom',
            ),
            (
                (433, 'Índice nacional de preços ao consumidor-amplo (IPCA)'),
                '433',
                'Índice nacional de preços ao consumidor-amplo (IPCA)',
            ),
        ],
    )
    def test_factory_handles_single_item_inputs(self, input_data, expected_code, expected_name):
        """Should correctly yield a single SGSCode instance for simple input types."""

        result = list(sgs_code_factory(input_data))

        assert len(result) == 1
        sgs_code = result[0]

        assert isinstance(sgs_code, SGSCode)
        assert sgs_code.code == expected_code
        assert sgs_code.name == expected_name

    @pytest.mark.parametrize(
        'input_dict, expected_set',
        [
            (
                {
                    123: None,
                    432: 'Taxa de juros - Meta Selic definida pelo Copom',
                    433: 'Índice nacional de preços ao consumidor-amplo (IPCA)',
                },
                {
                    ('123', None),
                    ('432', 'Taxa de juros - Meta Selic definida pelo Copom'),
                    ('433', 'Índice nacional de preços ao consumidor-amplo (IPCA)'),
                },
            ),
            (
                {
                    '12': 'Taxa de juros - CDI',
                    '1': 'Taxa de câmbio - Livre - Dólar americano (venda) - diário',
                },
                {
                    ('12', 'Taxa de juros - CDI'),
                    ('1', 'Taxa de câmbio - Livre - Dólar americano (venda) - diário'),
                },
            ),
            (
                {'282': None, 1178: 'Taxa de juros - Selic anualizada base 252'},
                {('282', None), ('1178', 'Taxa de juros - Selic anualizada base 252')},
            ),
        ],
    )
    def test_factory_handles_dictionary_inputs(self, input_dict, expected_set):
        """Should yield SGSCode instances for each item in a dictionary."""

        result = list(sgs_code_factory(input_dict))
        assert len(result) == len(expected_set)

        result_set = {(item.code, item.name) for item in result}
        assert result_set == expected_set

    def test_factory_handles_complex_nested_list(self):
        """Should correctly yield all SGSCode instances from a complex, nested list."""

        input_list = [
            123,
            '456',
            [789, (432, 'Taxa de juros - Meta Selic definida pelo Copom')],
            {'433': 'Índice nacional de preços ao consumidor-amplo (IPCA)'},
            SGSCode(12, 'Taxa de juros - CDI'),
        ]
        result = list(sgs_code_factory(input_list))
        assert len(result) == 6

        result_codes = [item.code for item in result]
        expected_codes = ['123', '456', '789', '432', '433', '12']
        assert result_codes == expected_codes

    def test_factory_handles_empty_list(self):
        """Should yield nothing for an empty list input."""

        result = list(sgs_code_factory([]))

        assert len(result) == 0

    def test_factory_handles_empty_dictionary(self):
        """Should yield nothing for an empty dictionary input."""

        result = list(sgs_code_factory({}))

        assert len(result) == 0

    def test_factory_raises_type_error_for_unsupported_type(self):
        """Should raise TypeError for an unsupported input type."""

        unsupported_input = {1, 2, 3}  # A set is not supported
        expected_message = 'Unsupported type for SGSCode factory: set'

        with pytest.raises(TypeError, match=expected_message):
            list(sgs_code_factory(unsupported_input))

    def test_factory_raises_index_error_for_incomplete_tuple(self):
        """Should raise IndexError for a tuple with only one element."""

        # A tuple input is expected to have two elements (code, name).
        with pytest.raises(IndexError):
            list(sgs_code_factory([(123,)]))

    def test_factory_handles_tuple_with_extra_elements(self):
        """Should handle tuples with more than 2 elements by ignoring extras."""

        input_data = (123, 'Name', 'Extra')
        result = list(sgs_code_factory(input_data))

        assert len(result) == 1
        assert result[0].code == '123'
        assert result[0].name == 'Name'

    def test_factory_handles_enum(self):
        """Should correctly yield SGSCode instance from Enum / IntEnum input."""

        result = list(sgs_code_factory(SGS.SELIC_META))

        assert len(result) == 1
        assert result[0].code == '432'
        assert result[0].name == 'SELIC_META'

    def test_factory_handles_dict_with_enum_keys(self):
        """Should correctly yield SGSCode instances from dict with Enum keys."""

        input_dict = {SGS.SELIC_META: 'Custom Selic', SGS.IPCA_MENSAL: None}
        result = list(sgs_code_factory(input_dict))

        assert len(result) == 2
        assert result[0].code == '432'
        assert result[0].name == 'Custom Selic'
        assert result[1].code == '433'
        assert result[1].name == 'IPCA_MENSAL'
