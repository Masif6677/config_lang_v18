"""Грамматика учебного конфигурационного языка для парсера Lark."""

CONFIG_GRAMMAR = r"""
    start: statement*

    statement: const_decl

    const_decl: NAME ":" value ";"

    ?value: number
          | array
          | const_expr

    number: NUMBER
    array: "<<" [value ("," value)* ","?] ">>"

    const_expr: "^[" expr_item+ "]"
    ?expr_item: number
              | array
              | NAME      -> var_ref
              | PLUS      -> op_plus
              | MOD_FUNC  -> op_mod
              | SORT_FUNC -> op_sort

    PLUS: "+"
    MOD_FUNC: "mod"
    SORT_FUNC: "sort"

    NAME: /[a-zA-Z]+/
    NUMBER: /[+-]?\d+/

    SINGLE_COMMENT: /C[^\r\n]*/
    MULTI_COMMENT: /\{-(.|\r|\n)*?-\}/

    %ignore SINGLE_COMMENT
    %ignore MULTI_COMMENT
    %ignore /\s+/
"""
