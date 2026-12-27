from django.test import TestCase

from banking.models import BankingDocument


class DocumentListFilterTests(TestCase):
    def setUp(self):
        self.loan = BankingDocument.objects.create(
            title="Loan application",
            content="",
            status="pending",
            document_type="loan_application",
            customer_name="Alex Example",
            customer_id="customer-1",
        )
        self.kyc = BankingDocument.objects.create(
            title="KYC document",
            content="",
            status="approved",
            document_type="kyc",
            customer_name="Sam Example",
            customer_id="customer-2",
        )

    def test_document_list_filters_by_type_and_status(self):
        cases = (
            ({"type": "loan_application"}, [self.loan]),
            ({"status": "approved"}, [self.kyc]),
            ({"type": "loan_application", "status": "pending"}, [self.loan]),
        )
        for params, expected in cases:
            with self.subTest(params=params):
                response = self.client.get("/", params)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(list(response.context["documents"]), expected)
