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


class DocumentUploadTests(TestCase):
    def test_upload_page_renders_form(self):
        response = self.client.get("/documents/upload")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<form method="post">')
        self.assertContains(response, "Upload Document")

    def test_upload_creates_document_and_workflow_tasks(self):
        response = self.client.post(
            "/documents/upload",
            {
                "title": "Loan application",
                "content": "Application details",
                "document_type": "loan_application",
                "customer_name": "Alex Example",
                "customer_id": "customer-1",
                "status": "pending",
            },
        )

        self.assertRedirects(response, "/")
        document = BankingDocument.objects.get(title="Loan application")
        self.assertEqual(document.tasks.count(), 3)
