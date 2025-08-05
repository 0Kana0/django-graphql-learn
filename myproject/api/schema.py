import graphene
from graphene_django import DjangoObjectType
from . models import Client, Department

# ===== TYPE ===============

# ===== Department =====
class DepartmentType(DjangoObjectType):
    class Meta:
        model = Department
        fields = (
            "id", 
            "name", 
            "code", 
            "description", 
            "created_at",
            "updated_at"
        )
# ===== Department =====

# ===== Client =====
class ClientType(DjangoObjectType):
    class Meta:
        model = Client
        fields = (
            "id",
            "firstname",
            "lastname",
            "city",
            "department",
            "created_at",
            "updated_at"
        )
# ===== Client =====

# ===== TYPE ===============

# ===== QUERY ===============

class Query(graphene.ObjectType):

    # ===== Department =====
    departments = graphene.List(DepartmentType)
    department = graphene.Field(DepartmentType, id=graphene.Int(required=True))

    def resolve_departments(self, info):
        return Department.objects.all()

    def resolve_department(self, info, id):
        return Department.objects.filter(id=id).first()
    # ===== Department =====

    # ===== Client =====
    clients = graphene.List(ClientType)
    client = graphene.Field(ClientType, id=graphene.Int(required=True))  # ✅ เพิ่ม get_one

    def resolve_clients(self, info):
        return Client.objects.select_related("department").all()

    def resolve_client(self, info, id):
        return Client.objects.filter(id=id).select_related("department").first()
    # ===== Client =====
        
# ===== QUERY ===============

# ===== MUTATIONS ===============

# ===== Department =====
class CreateDepartment(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        code = graphene.String(required=True)
        description = graphene.String()

    department = graphene.Field(DepartmentType)

    def mutate(self, info, name, code, description=None):
        department = Department(name=name, code=code, description=description)
        department.save()
        return CreateDepartment(department=department)

class UpdateDepartment(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        name = graphene.String()
        code = graphene.String()
        description = graphene.String()

    department = graphene.Field(DepartmentType)

    def mutate(self, info, id, name=None, code=None, description=None):
        try:
            department = Department.objects.get(pk=id)
        except Department.DoesNotExist:
            raise Exception("Department not found")

        if name:
            department.name = name
        if code:
            department.code = code
        if description is not None:
            department.description = description

        department.save()
        return UpdateDepartment(department=department)

class DeleteDepartment(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()

    def mutate(self, info, id):
        try:
            department = Department.objects.get(pk=id)
            department.delete()
            return DeleteDepartment(success=True)
        except Department.DoesNotExist:
            return DeleteDepartment(success=False)
# ===== Department =====

# ===== Client =====
class CreateClient(graphene.Mutation):
    class Arguments:
        firstname = graphene.String(required=True)
        lastname = graphene.String(required=True)
        city = graphene.String(required=True)
        department_id = graphene.ID(required=True)

    client = graphene.Field(ClientType)

    def mutate(self, info, firstname, lastname, city, department_id):
        try:
            department = Department.objects.get(pk=department_id)
        except Department.DoesNotExist:
            raise Exception("Department not found")

        client = Client(
            firstname=firstname,
            lastname=lastname,
            city=city,
            department=department
        )
        client.save()
        return CreateClient(client=client)
    
class UpdateClient(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        firstname = graphene.String()
        lastname = graphene.String()
        city = graphene.String()
        department_id = graphene.ID()

    client = graphene.Field(ClientType)

    def mutate(self, info, id, firstname=None, lastname=None, city=None, department_id=None):
        try:
            client = Client.objects.get(pk=id)
        except Client.DoesNotExist:
            raise Exception("Client not found")

        if firstname is not None:
            client.firstname = firstname
        if lastname is not None:
            client.lastname = lastname
        if city is not None:
            client.city = city
        if department_id is not None:
            try:
                department = Department.objects.get(pk=department_id)
                client.department = department
            except Department.DoesNotExist:
                raise Exception("Department not found")

        client.save()
        return UpdateClient(client=client)

class DeleteClient(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()

    def mutate(self, info, id):
        try:
            client = Client.objects.get(pk=id)
            client.delete()
            return DeleteClient(success=True)
        except Client.DoesNotExist:
            return DeleteClient(success=False)

# ===== Client =====

# ===== MUTATIONS ===============


# ===== ROOT MUTATION ===============

class Mutation(graphene.ObjectType):
    # ===== Department =====
    create_department = CreateDepartment.Field()
    update_department = UpdateDepartment.Field()
    delete_department = DeleteDepartment.Field()
    # ===== Department =====

    # ===== Client =====
    create_client = CreateClient.Field()
    update_client = UpdateClient.Field()
    delete_client = DeleteClient.Field()
    # ===== Client =====
    
# ===== ROOT MUTATION ===============

schema = graphene.Schema(query=Query, mutation=Mutation)