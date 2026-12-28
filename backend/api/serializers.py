from rest_framework import serializers
from clients.models import Client
from companies.models import Company
from invoices.models import Invoice, InvoiceLine
from django.db import transaction


class ClientSerializer(serializers.ModelSerializer):
    """
    Convierte los clientes de Django a JSON
    y valida los datos recibidos desde la API.
    """

    class Meta:
        model = Client
        fields = [
            "id",
            "name",
            "tax_id",
            "address",
            "postal_code",
            "city",
            "province",
            "country",
            "email",
            "phone",
        ]
        read_only_fields = ["id"]


class CompanySerializer(serializers.ModelSerializer):
    """
    Convierte las empresas de Django a JSON
    y valida los datos recibidos desde la API.
    """

    class Meta:
        model = Company
        fields = [
            "id",
            "name",
            "tax_id",
            "address",
            "postal_code",
            "city",
            "province",
            "country",
            "email",
            "phone",

            # Imágenes asociadas a la empresa.
            "logo",
            "stamp",

            "bank_account_holder",
            "iban",
        ]
        read_only_fields = ["id"]


class InvoiceLineSerializer(serializers.ModelSerializer):
    """
    Convierte las líneas de factura a JSON
    y valida los datos recibidos.
    """

    # Permite recibir el identificador al modificar una línea existente.
    id = serializers.IntegerField(required=False)

    # El subtotal se calcula automáticamente desde el modelo.
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = InvoiceLine
        fields = [
            "id",
            "description",
            "quantity",
            "unit_price",
            "subtotal",
        ]
        read_only_fields = ["subtotal"]

class InvoiceSerializer(serializers.ModelSerializer):
    """
    Convierte las facturas a JSON e incluye
    sus líneas de conceptos.
    """

    lines = InvoiceLineSerializer(
        many=True,
        required=True
    )

    # Devuelve el nombre de la empresa asociada a la factura.
    company_name = serializers.CharField(
        source="company.name",
        read_only=True
    )

    # Devuelve el nombre del cliente asociado a la factura.
    client_name = serializers.CharField(
        source="client.name",
        read_only=True
    )

    subtotal = serializers.ReadOnlyField()
    tax_total = serializers.ReadOnlyField()
    total = serializers.ReadOnlyField()

    class Meta:
        model = Invoice
        fields = [
            "id",
            "company",
            "company_name",
            "client",
            "client_name",
            "number",
            "issue_date",
            "due_date",
            "status",
            "notes",
            "payment_method",
            "bank_details",
            "tax_rate",
            "client_data",
            "subtotal",
            "tax_total",
            "total",
            "lines",
        ]
        read_only_fields = [
            "id",
            "client_data",
            "subtotal",
            "tax_total",
            "total",
        ]

    
    def validate(self, attrs):
        """
        Comprueba que la empresa y el cliente
        pertenecen al usuario autenticado.
        También permite modificaciones parciales.
        """

        request = self.context.get("request")

        if request is None or not request.user.is_authenticated:
            raise serializers.ValidationError(
                "Debes iniciar sesión para gestionar facturas."
            )

        # En una modificación utilizamos los datos actuales
        # cuando no se envían nuevos valores.
        company = attrs.get(
            "company",
            self.instance.company if self.instance else None
        )

        client = attrs.get(
            "client",
            self.instance.client if self.instance else None
        )

        if company.owner != request.user:
            raise serializers.ValidationError(
                {"company": "No puedes utilizar esta empresa."}
            )

        if client.owner != request.user:
            raise serializers.ValidationError(
                {"client": "No puedes utilizar este cliente."}
            )

        return attrs

    
    @transaction.atomic
    def create(self, validated_data):
        """
        Crea la factura y sus líneas, conservando
        los datos históricos del cliente y la empresa.
        """

        # Extraemos las líneas de conceptos.
        lines_data = validated_data.pop("lines")

        # Recuperamos la empresa y el cliente.
        company = validated_data["company"]
        client = validated_data["client"]

        # Guardamos una copia de los datos del cliente.
        validated_data["client_data"] = {
            "name": client.name,
            "tax_id": client.tax_id,
            "address": client.address,
            "postal_code": client.postal_code,
            "city": client.city,
            "province": client.province,
            "country": client.country,
            "email": client.email,
            "phone": client.phone,
        }

        # Copiamos los datos bancarios de la empresa.
        if validated_data.get("payment_method") == "transfer":
            validated_data["bank_details"] = (
                f"Titular: {company.bank_account_holder}\n"
                f"IBAN: {company.iban}"
            )
        else:
            validated_data["bank_details"] = ""

        # Creamos la factura.
        invoice = Invoice.objects.create(**validated_data)

        # Guardamos todas sus líneas.
        for line_data in lines_data:
            InvoiceLine.objects.create(
                invoice=invoice,
                **line_data
            )

        return invoice

    
    
    @transaction.atomic
    def update(self, instance, validated_data):
        """
        Actualiza una factura y gestiona sus líneas
        conservando los identificadores existentes.
        """

        # Extraemos las líneas, si se han enviado.
        lines_data = validated_data.pop("lines", None)

        # Recuperamos el cliente seleccionado.
        client = validated_data.get("client", instance.client)

        # Actualizamos la copia histórica del cliente.
        instance.client_data = {
            "name": client.name,
            "tax_id": client.tax_id,
            "address": client.address,
            "postal_code": client.postal_code,
            "city": client.city,
            "province": client.province,
            "country": client.country,
            "email": client.email,
            "phone": client.phone,
        }

        # Recuperamos la empresa de la factura.
        company = validated_data.get("company", instance.company)

        # Actualizamos los datos bancarios.
        payment_method = validated_data.get(
            "payment_method",
            instance.payment_method
        )

        if payment_method == "transfer":
            instance.bank_details = (
                f"Titular: {company.bank_account_holder}\n"
                f"IBAN: {company.iban}"
            )
        else:
            instance.bank_details = ""

        # Actualizamos los campos principales.
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        # Gestionamos las líneas solo si se han enviado.
        if lines_data is not None:
            existing_lines = {
                line.id: line
                for line in instance.lines.all()
            }

            updated_ids = set()

            for line_data in lines_data:
                line_id = line_data.pop("id", None)

                if line_id is not None:
                    if line_id not in existing_lines:
                        raise serializers.ValidationError({
                            "lines": (
                                f"La línea {line_id} no pertenece "
                                "a esta factura."
                            )
                        })

                    if line_id in updated_ids:
                        raise serializers.ValidationError({
                            "lines": (
                                f"La línea {line_id} está repetida."
                            )
                        })

                    line = existing_lines[line_id]

                    for attr, value in line_data.items():
                        setattr(line, attr, value)

                    line.save()
                    updated_ids.add(line_id)

                else:
                    new_line = InvoiceLine.objects.create(
                        invoice=instance,
                        **line_data
                    )
                    updated_ids.add(new_line.id)

            # Eliminamos únicamente las líneas que no se han enviado.
            for line_id, line in existing_lines.items():
                if line_id not in updated_ids:
                    line.delete()

        return instance
