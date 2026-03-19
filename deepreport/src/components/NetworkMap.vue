<template>
  <div id="app" v-if="nodes.length">
    <network
      :nodeList="nodes"
      :linkList="links"
      :svgSize="svgSize"
      :linkTextKey="linkTextKey"
      :linkDistance="65"
      :nodeSize="10"
    ></network>
  </div>
</template>

<script>
import Network from "./Network.vue";

export default {
  name: "app",
  props: {
    links: {
      type: Array,
      default: () => [],
    },
  },
  components: {
    Network,
  },
  watch: {
    links() {
      this.nodes = [];
      this.initNodes();
    },
  },
  data() {
    return {
      nodes: [],
      svgSize: {
        width: 620,
        height: 360,
      },
      linkTextKey: "rela",
      linkTypeKey: "confidence",
    };
  },
  mounted() {

    this.$nextTick(() => {
      const mapBox = document.getElementById("map");
      console.log('mapBox', mapBox)
      this.svgSize = {
        width: mapBox.offsetWidth - 24,
        height: mapBox.offsetHeight - 24,
      };
      //   setTimeout(this.initNodes, 10)
      this.initNodes();
    });
  },
  methods: {
    initNodes() {
      const all_nodes = [];
      for (let i = 0; i < this.links.length; i++) {
        if (all_nodes.indexOf(this.links[i].source) < 0) {
          this.nodes.push({ id: this.links[i].source, type: 1 });
          all_nodes.push(this.links[i].source);
        }
        if (all_nodes.indexOf(this.links[i].target) < 0) {
          this.nodes.push({ id: this.links[i].target, type: 1 });
          all_nodes.push(this.links[i].target);
        }
      }
    },
  },
};
</script>

<style>
body {
  margin: 0;
}
#network svg {
  background: none !important;
}
</style>
