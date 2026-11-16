import unittest

from proteus import Model
from trytond.modules.company.tests.tools import create_company, get_company
from trytond.tests.test_tryton import drop_db
from trytond.tests.tools import activate_modules


class TestAssetCatalog(unittest.TestCase):

    def setUp(self):
        drop_db()
        super().setUp()

    def tearDown(self):
        drop_db()
        super().tearDown()

    def test(self):
        config = activate_modules('asset_attribute')
        create_company(config=config)
        company = get_company(config=config)
        Attribute = Model.get('asset.attribute')
        AttributeSet = Model.get('asset.attribute.set')
        Asset = Model.get('asset')
        brand = Attribute(name='brand', string='Brand', type_='char')
        chassis = Attribute(name='chassis', string='Chassis', type_='char')
        capacity = Attribute(name='capacity', string='Capacity', type_='integer')
        Attribute.save([brand, chassis, capacity])
        vehicle = AttributeSet(name='Vehicle')
        vehicle.attributes.extend([brand, chassis, capacity])
        vehicle.save()
        crane = Asset(company=company, name='Mobile crane',
            attribute_set=vehicle, attributes={
                'brand': 'Liebherr', 'chassis': 'VIN-AB123', 'capacity': 35000})
        truck = Asset(company=company, name='Flatbed truck',
            attribute_set=vehicle, attributes={'brand': 'Volvo'})
        empty = Asset(company=company, name='Trailer',
            attribute_set=vehicle)
        plain = Asset(company=company, name='Winch')
        Asset.save([crane, truck, empty, plain])
        for term, record in [('liebherr', crane), ('ab123', crane),
                ('volvo', truck), (crane.code, crane), ('Mobile crane', crane)]:
            self.assertEqual(Asset.find([('rec_name', 'ilike', '%' + term + '%')]),
                [record])
        self.assertEqual(Asset.find([('rec_name', '=', 'VIN-AB123')]), [crane])
        self.assertFalse(Asset.find([('rec_name', 'ilike', '%35000%')]))
        self.assertEqual(set(Asset.find([('rec_name', 'not ilike', '%liebherr%')])),
            {truck, empty, plain})
        self.assertEqual(set(Asset.find([('rec_name', '!=', 'VIN-AB123')])),
            {truck, empty, plain})
        crane.attributes = dict(crane.attributes, chassis='VIN-NEW456')
        crane.save()
        self.assertFalse(Asset.find([('rec_name', 'ilike', '%AB123%')]))
        self.assertEqual(Asset.find([('rec_name', 'ilike', '%NEW456%')]), [crane])
        duplicate, = Asset.duplicate([crane])
        self.assertEqual(duplicate.attribute_set, vehicle)
        self.assertEqual(duplicate.attributes, crane.attributes)
        self.assertEqual(set(Asset.find([('rec_name', 'ilike', '%NEW456%')])),
            {crane, duplicate})
        # Assigning a set and its values to an existing asset is one UI save.
        plain.attribute_set = vehicle
        plain.attributes = {'chassis': 'WINCH-789'}
        plain.save()
        plain.reload()
        self.assertEqual(plain.attribute_set, vehicle)
        self.assertEqual(plain.attributes, {'chassis': 'WINCH-789'})
        self.assertEqual(Asset.find([('rec_name', 'ilike', '%WINCH-789%')]), [plain])
