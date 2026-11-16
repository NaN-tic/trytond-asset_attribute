#This file is part of Tryton.  The COPYRIGHT file at the top level of
#this repository contains the full copyright notices and license terms.
from trytond.model import ModelSQL, ModelView, DictSchemaMixin, fields
from trytond.pyson import Bool, Eval
from trytond.pool import Pool, PoolMeta


class AssetAttributeSet(ModelSQL, ModelView):
    "Asset Attribute Set"
    __name__ = 'asset.attribute.set'
    name = fields.Char('Name', required=True, translate=True)
    attributes = fields.Many2Many('asset.attribute-asset.attribute-set',
        'attribute_set', 'attribute', 'Attributes')


class AssetAttribute(DictSchemaMixin, ModelSQL, ModelView):
    "Asset Attribute"
    __name__ = 'asset.attribute'
    sets = fields.Many2Many('asset.attribute-asset.attribute-set',
        'attribute', 'attribute_set', 'Sets')


class AssetAttributeAttributeSet(ModelSQL):
    "Asset Attribute - Set"
    __name__ = 'asset.attribute-asset.attribute-set'
    attribute = fields.Many2One('asset.attribute', 'Attribute',
        ondelete='CASCADE', required=True)
    attribute_set = fields.Many2One('asset.attribute.set', 'Set',
        ondelete='CASCADE', required=True)


class Asset(metaclass=PoolMeta):
    __name__ = 'asset'
    attribute_set = fields.Many2One('asset.attribute.set', 'Set')
    attributes = fields.Dict('asset.attribute', 'Attributes',
        domain=[
            ('sets', '=', Eval('attribute_set', -1)),
            ],
        states={
            'editable': Bool(Eval('attribute_set')),
            })

    @classmethod
    def search_rec_name(cls, name, clause):
        Attribute = Pool().get('asset.attribute')
        negative = clause[1].startswith(('!', 'not '))
        domain = ['AND' if negative else 'OR',
            super().search_rec_name(name, clause)]
        for attribute in Attribute.search([('type_', '=', 'char')]):
            field = 'attributes.' + attribute.name
            condition = (field, *clause[1:])
            if negative:
                condition = ['OR', (field, '=', None), condition]
            domain.append(condition)
        return domain
