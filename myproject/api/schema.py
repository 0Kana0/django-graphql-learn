import graphene
from graphene_django import DjangoObjectType
from . models import Client

class ClientType(DjangoObjectType):
    class Meta:
        model = Client
        fields = (
            "id",
            "firstname",
            "lastname",
            "city"
        )

# ===== QUERY =====

class Query(graphene.ObjectType):
    clients = graphene.List(ClientType)
    client = graphene.Field(ClientType, id=graphene.Int(required=True))  # ✅ เพิ่ม get_one

    def resolve_clients(root, info):
        return Client.objects.all()

    def resolve_client(root, info, id):
        try:
            return Client.objects.get(pk=id)
        except Client.DoesNotExist:
            return None
        
# ===== QUERY =====

# ===== MUTATIONS =====

class CreateClient(graphene.Mutation):
    class Arguments:
        firstname = graphene.String(required=True)
        lastname = graphene.String(required=True)
        city = graphene.String(required=True)

    client = graphene.Field(ClientType)

    def mutate(self, info, firstname, lastname, city):
        client = Client(firstname=firstname, lastname=lastname, city=city)
        client.save()
        return CreateClient(client=client)
    

class UpdateClient(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)
        firstname = graphene.String()
        lastname = graphene.String()
        city = graphene.String()

    client = graphene.Field(ClientType)

    def mutate(self, info, id, firstname=None, lastname=None, city=None):
        try:
            client = Client.objects.get(pk=id)
        except Client.DoesNotExist:
            raise Exception("Client not found")

        if firstname:
            client.firstname = firstname
        if lastname:
            client.lastname = lastname
        if city:
            client.city = city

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

# ===== MUTATIONS =====


# ===== ROOT MUTATION =====

class Mutation(graphene.ObjectType):
    create_client = CreateClient.Field()
    update_client = UpdateClient.Field()
    delete_client = DeleteClient.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)