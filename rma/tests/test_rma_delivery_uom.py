from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestRmaDeliveryUom(TransactionCase):
    """ La consegna al cliente di un RMA usa l'unità della riga RMA, non una scelta a mano. """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.dozen = cls.env.ref("uom.product_uom_dozen")
        cls.product = cls.env["product.product"].create({
            "name": "Prodotto RMA demo", "type": "product", "uom_id": cls.dozen.id, "uom_po_id": cls.dozen.id,
        })
        cls.partner = cls.env["res.partner"].create({"name": "Cliente RMA demo"})

    def _rma(self, lines):
        return self.env["rma"].create({
            "partner_id": self.partner.id,
            "line_ids": [(0, 0, {"product_id": self.product.id, "qty": qty, "product_uom": self.dozen.id})
                         for qty in lines],
        })

    def _wizard_defaults(self, rma, delivery_type):
        return self.env["rma.delivery.wizard"].with_context(
            active_ids=rma.ids, active_model="rma", rma_delivery_type=delivery_type,
        ).default_get(["product_uom", "product_uom_qty", "line_ids", "type"])

    def test_return_uses_rma_line_uom(self):
        rma = self._rma([2])
        defaults = self._wizard_defaults(rma, "return")
        self.assertEqual(defaults.get("product_uom"), self.dozen.id)

    def test_replace_lines_use_rma_line_uom(self):
        rma = self._rma([1])
        defaults = self._wizard_defaults(rma, "replace")
        self.assertEqual(defaults["line_ids"][0][2]["product_uom"], self.dozen.id)
