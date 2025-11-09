#!/usr/bin/env python
# encoding: utf-8

# ------------------------------------------------------------------------------
#  Name: test_sgs_code_factory.py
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

from sgs.series import SGSCode, sgs_code_factory

class TestSGSCodeFactory:
    """Test suite for the sgs_code_factory function."""

    @pytest.mark.parametrize(
        'input_data, expected_code, expected_name',
        [
            (123, '123', None),
            ('456', '456', None),
            (
                (789, None),
                '789', None
            ),
            (
                SGSCode(432, 'Taxa de juros - Meta Selic definida pelo Copom'),
                '432', 'Taxa de juros - Meta Selic definida pelo Copom'
            ),
            (
                (433, 'Índice nacional de preços ao consumidor-amplo (IPCA)'),
                '433', 'Índice nacional de preços ao consumidor-amplo (IPCA)'
            )
        ]
    )
    def test_factory_handles_single_item_inputs(self, input_data, expected_code, expected_name):
        """Should correctly yield a single SGSCode instance for simple input types."""

        # The factory returns a generator, so we convert it to a list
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
                {
                    '282': None,
                    1178: 'Taxa de juros - Selic anualizada base 252'
                },
                {('282', None), ('1178', 'Taxa de juros - Selic anualizada base 252')},
            )
        ]
    )
    def test_factory_handles_dictionary_inputs(self, input_dict, expected_set):
        """Should yield SGSCode instances for each item in a dictionary."""

        result = list(sgs_code_factory(input_dict))
        assert len(result) == len(expected_set)
        
        result_set = {(item.code, item.name) for item in result}
        assert result_set == expected_set

    def test_factory_handles_complex_nested_list(self):
        """Should correctly yield all SGSCode instances from a complex, nested list."""

        input_list = [123,
                      '456',
                      [789, (432, 'Taxa de juros - Meta Selic definida pelo Copom')],
                      {'433': 'Índice nacional de preços ao consumidor-amplo (IPCA)'},
                      SGSCode(12, 'Taxa de juros - CDI')]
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

        # A tuple input is expected to have two elements (code, name)
        with pytest.raises(IndexError):
            list(sgs_code_factory([(123,)]))
